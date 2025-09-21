import os
import json
import hashlib
import csv
import io
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, Response
from dotenv import load_dotenv
import openai
from db import (
    init_db, create_survey, get_survey_by_slug, get_survey_by_id,
    get_all_surveys, get_questions_by_survey, get_questions_by_slug,
    insert_response, get_responses_by_survey, delete_responses_by_survey,
    get_response_counts_by_question, get_response_by_id, hash_ip,
    get_respondents_by_survey, get_responses_by_respondent
)
from prompts import SYSTEM_PROMPT, create_best_response_prompt, normalize_llm_output

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SESSION_SECRET', 'dev-secret-change-in-production')

# Configuration
ADMIN_PIN = os.getenv('ADMIN_PIN', '1234')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
MODEL_NAME = os.getenv('MODEL_NAME', 'gpt-4o-mini')

# Initialize OpenAI client
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

# Initialize database
init_db()

def admin_required(f):
    """Decorator to require admin authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def validate_content(content: str, max_length: int = 800) -> str:
    """Validate and clean user content."""
    if not content or not content.strip():
        raise ValueError("Content cannot be empty")
    
    # Strip and limit length
    content = content.strip()[:max_length]
    
    # Remove control characters except newlines and tabs
    content = ''.join(char for char in content 
                     if ord(char) >= 32 or char in '\n\t')
    
    return content

# Public routes (students)
@app.route('/s/<slug>')
def student_form(slug):
    """Student submission form."""
    survey = get_survey_by_slug(slug)
    if not survey:
        return render_template('error.html', 
                             message="Survey not found"), 404
    
    questions = get_questions_by_slug(slug)
    return render_template('student_form.html', 
                         survey=survey, questions=questions)

@app.route('/api/surveys/<slug>/submit', methods=['POST'])
def submit_responses(slug):
    """Handle student response submission."""
    try:
        survey = get_survey_by_slug(slug)
        if not survey:
            return jsonify({'error': 'Survey not found'}), 404
        
        data = request.get_json()
        if not data or 'answers' not in data:
            return jsonify({'error': 'Invalid request'}), 400
        
        # Get client metadata
        client_meta = json.dumps({
            'ip_hash': hash_ip(request.remote_addr or ''),
            'user_agent': request.headers.get('User-Agent', '')[:200]
        })
        
        # Insert each response
        for answer in data['answers']:
            question_id = answer.get('question_id')
            content = answer.get('content', '')
            
            if not question_id or not content:
                continue
            
            try:
                content = validate_content(content)
                insert_response(survey['id'], question_id, content, client_meta)
            except ValueError as e:
                return jsonify({'error': str(e)}), 400
        
        return jsonify({'ok': True})
    
    except Exception as e:
        app.logger.error(f"Submit error: {e}")
        return jsonify({'error': 'Server error'}), 500

# Admin routes
@app.route('/admin')
def admin_dashboard():
    """Admin dashboard or login."""
    if not session.get('is_admin'):
        return render_template('admin_login.html')
    
    surveys = get_all_surveys()
    return render_template('admin_dashboard.html', surveys=surveys)

@app.route('/admin/login', methods=['POST'])
def admin_login():
    """Handle admin login."""
    pin = request.form.get('pin', '').strip()
    if pin == ADMIN_PIN:
        session['is_admin'] = True
        return redirect(url_for('admin_dashboard'))
    else:
        flash('Invalid PIN')
        return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout."""
    session.pop('is_admin', None)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/surveys/new')
@admin_required
def new_survey_form():
    """New survey creation form."""
    return render_template('admin_new_survey.html')

@app.route('/admin/surveys', methods=['POST'])
@admin_required
def create_survey_route():
    """Create a new survey."""
    title = request.form.get('title', '').strip()
    if not title:
        flash('Survey title is required')
        return redirect(url_for('new_survey_form'))
    
    # Get questions (up to 5)
    questions = []
    for i in range(1, 6):
        question = request.form.get(f'question_{i}', '').strip()
        if question:
            questions.append(question)
    
    if not questions:
        flash('At least one question is required')
        return redirect(url_for('new_survey_form'))
    
    survey_id, slug = create_survey(title, questions)
    return redirect(url_for('admin_survey', survey_id=survey_id))

@app.route('/admin/surveys/<int:survey_id>')
@admin_required
def admin_survey(survey_id):
    """Admin survey management page."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return render_template('error.html', 
                             message="Survey not found"), 404
    
    questions = get_questions_by_survey(survey_id)
    response_counts = get_response_counts_by_question(survey_id)
    
    return render_template('admin_survey.html',
                         survey=survey, questions=questions,
                         response_counts=response_counts)

@app.route('/admin/surveys/<int:survey_id>/respondents')
@admin_required
def admin_respondents(survey_id):
    """Admin respondent view for seeing individual complete responses."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return render_template('error.html', 
                             message="Survey not found"), 404
    
    questions = get_questions_by_survey(survey_id)
    respondents = get_respondents_by_survey(survey_id)
    
    # Get selected respondent's responses
    selected_respondent = request.args.get('respondent')
    respondent_responses = []
    if selected_respondent:
        respondent_responses = get_responses_by_respondent(survey_id, selected_respondent)
    
    return render_template('admin_respondents.html',
                         survey=survey, questions=questions,
                         respondents=respondents, selected_respondent=selected_respondent,
                         respondent_responses=respondent_responses)

@app.route('/admin/surveys/<int:survey_id>/responses', methods=['DELETE'])
@admin_required
def delete_survey_responses(survey_id):
    """Delete all responses for a survey."""
    deleted_count = delete_responses_by_survey(survey_id)
    return jsonify({'deleted': deleted_count})

@app.route('/admin/surveys/<int:survey_id>/download/csv')
@admin_required
def download_responses_csv(survey_id):
    """Download all responses for a survey as CSV."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return "Survey not found", 404
    
    questions = get_questions_by_survey(survey_id)
    responses = get_responses_by_survey(survey_id)
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    header = ['Response ID', 'Question', 'Answer', 'Submitted At', 'Client Info']
    writer.writerow(header)
    
    # Write responses
    for response in responses:
        client_meta = json.loads(response.get('client_meta', '{}')) if response.get('client_meta') else {}
        client_info = f"IP Hash: {client_meta.get('ip_hash', 'N/A')}"
        
        writer.writerow([
            response['id'],
            response['question_prompt'],
            response['content'],
            response['created_at'],
            client_info
        ])
    
    # Prepare response
    output.seek(0)
    filename = f"{survey['slug']}_responses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'}
    )

@app.route('/admin/surveys/<int:survey_id>/download/txt')
@admin_required
def download_responses_txt(survey_id):
    """Download all responses for a survey as formatted text."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return "Survey not found", 404
    
    questions = get_questions_by_survey(survey_id)
    responses = get_responses_by_survey(survey_id)
    
    # Group responses by respondent
    respondents = get_respondents_by_survey(survey_id)
    
    # Create formatted text
    output = io.StringIO()
    output.write(f"{survey['title']}\n")
    output.write("=" * len(survey['title']) + "\n\n")
    
    if not respondents:
        output.write("No responses yet.\n")
    else:
        for i, respondent in enumerate(respondents, 1):
            client_meta = json.loads(respondent.get('client_meta', '{}')) if respondent.get('client_meta') else {}
            output.write(f"Respondent #{i} (Submitted: {respondent['created_at']})\n")
            output.write("-" * 50 + "\n")
            
            # Get all responses for this respondent
            respondent_responses = get_responses_by_respondent(survey_id, respondent['client_meta'])
            
            for response in respondent_responses:
                output.write(f"{response['question_position']}. {response['question_prompt']}\n")
                output.write(f"{response['content']}\n\n")
            
            output.write("\n")
    
    # Prepare response
    output.seek(0)
    filename = f"{survey['slug']}_responses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    return Response(
        output.getvalue(),
        mimetype='text/plain',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'}
    )

@app.route('/admin/surveys/<int:survey_id>/download/json')
@admin_required
def download_responses_json(survey_id):
    """Download all responses for a survey as JSON."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return "Survey not found", 404
    
    questions = get_questions_by_survey(survey_id)
    responses = get_responses_by_survey(survey_id)
    respondents = get_respondents_by_survey(survey_id)
    
    # Create structured data
    data = {
        'survey': {
            'id': survey['id'],
            'title': survey['title'],
            'slug': survey['slug'],
            'created_at': survey['created_at']
        },
        'questions': [dict(q) for q in questions],
        'responses': [dict(r) for r in responses],
        'respondents': [dict(r) for r in respondents],
        'export_timestamp': datetime.now().isoformat()
    }
    
    filename = f"{survey['slug']}_responses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    return Response(
        json.dumps(data, indent=2),
        mimetype='application/json',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'}
    )

@app.route('/admin/api-key', methods=['GET', 'POST'])
@admin_required
def manage_api_key():
    """Manage OpenAI API key for this session."""
    if request.method == 'POST':
        api_key = request.form.get('api_key', '').strip()
        if api_key:
            session['openai_api_key'] = api_key
            flash('API key set for this session', 'success')
        else:
            session.pop('openai_api_key', None)
            flash('API key cleared', 'success')
        return redirect(request.referrer or url_for('admin_dashboard'))
    
    # GET request - show the form
    has_key = bool(session.get('openai_api_key') or OPENAI_API_KEY)
    return render_template('admin_api_key.html', has_key=has_key)

@app.route('/admin/surveys/<int:survey_id>/best', methods=['POST'])
@admin_required
def get_best_response(survey_id):
    """Get the best response using LLM."""
    # Check for API key in session first, then environment
    api_key = session.get('openai_api_key') or OPENAI_API_KEY
    if not api_key:
        return jsonify({'error': 'OpenAI API key not configured. Please set it in Admin → API Key.'}), 500
    
    try:
        data = request.get_json()
        criterion = data.get('criterion', '').strip()
        question_id = data.get('question_id')
        
        if not criterion:
            return jsonify({'error': 'Criterion is required'}), 400
        
        # Get responses
        responses = get_responses_by_survey(survey_id, question_id)
        if not responses:
            return jsonify({'error': 'No responses available yet. Collect some student responses first.'}), 400
        
        # Create prompt and call LLM
        user_prompt = create_best_response_prompt(criterion, responses)
        
        # Create a temporary OpenAI client with the session API key
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0,
            max_tokens=1200
        )
        
        raw_output = response.choices[0].message.content
        best_response_text = normalize_llm_output(raw_output)
        
        # Find the matching response ID
        response_id = None
        for resp in responses:
            if resp['content'].strip() == best_response_text:
                response_id = resp['id']
                break
        
        return jsonify({
            'best_response': best_response_text,
            'response_id': response_id
        })
    
    except Exception as e:
        app.logger.error(f"LLM error: {e}")
        return jsonify({'error': 'Failed to get best response'}), 500

# Presenter routes
@app.route('/present/<int:survey_id>')
@admin_required
def presenter(survey_id):
    """Presenter view for displaying responses."""
    survey = get_survey_by_id(survey_id)
    if not survey:
        return render_template('error.html', 
                             message="Survey not found"), 404
    
    question_id = request.args.get('question_id', type=int)
    response_id = request.args.get('response_id', type=int)
    order = request.args.get('order', 'latest')  # 'latest', 'random'
    
    questions = get_questions_by_survey(survey_id)
    responses = get_responses_by_survey(survey_id, question_id)
    
    return render_template('presenter.html',
                         survey=survey, questions=questions,
                         responses=responses, current_question_id=question_id,
                         current_response_id=response_id, order=order)

# API routes
@app.route('/api/surveys/<int:survey_id>/responses')
@admin_required
def api_get_responses(survey_id):
    """API endpoint to get responses."""
    question_id = request.args.get('question_id', type=int)
    responses = get_responses_by_survey(survey_id, question_id)
    return jsonify(responses)

# Utility routes
@app.route('/healthz')
def health_check():
    """Health check endpoint."""
    return jsonify({'ok': True})

@app.route('/')
def index():
    """Root redirect to admin."""
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
