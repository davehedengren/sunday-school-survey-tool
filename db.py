import sqlite3
import os
import hashlib
import secrets
from typing import List, Dict, Optional, Tuple
from datetime import datetime

DATABASE_PATH = 'data.db'

def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema."""
    conn = get_db()
    with open('schema.sql', 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

def generate_slug() -> str:
    """Generate a random slug for survey URLs."""
    return secrets.token_urlsafe(8)

def hash_ip(ip: str) -> str:
    """Hash IP address for privacy."""
    return hashlib.sha256(ip.encode()).hexdigest()[:16]

# Survey operations
def create_survey(title: str, questions: List[str]) -> Tuple[int, str]:
    """Create a new survey with questions. Returns (survey_id, slug)."""
    conn = get_db()
    slug = generate_slug()
    
    # Insert survey
    cursor = conn.execute(
        'INSERT INTO survey (slug, title) VALUES (?, ?)',
        (slug, title)
    )
    survey_id = cursor.lastrowid
    
    # Insert questions
    for i, prompt in enumerate(questions, 1):
        conn.execute(
            'INSERT INTO question (survey_id, position, prompt) VALUES (?, ?, ?)',
            (survey_id, i, prompt)
        )
    
    conn.commit()
    conn.close()
    return survey_id, slug

def get_survey_by_slug(slug: str) -> Optional[Dict]:
    """Get survey by slug."""
    conn = get_db()
    survey = conn.execute(
        'SELECT * FROM survey WHERE slug = ?', (slug,)
    ).fetchone()
    conn.close()
    return dict(survey) if survey else None

def get_survey_by_id(survey_id: int) -> Optional[Dict]:
    """Get survey by ID."""
    conn = get_db()
    survey = conn.execute(
        'SELECT * FROM survey WHERE id = ?', (survey_id,)
    ).fetchone()
    conn.close()
    return dict(survey) if survey else None

def get_all_surveys() -> List[Dict]:
    """Get all surveys with response counts."""
    conn = get_db()
    surveys = conn.execute('''
        SELECT s.*, COUNT(DISTINCT r.id) as response_count
        FROM survey s
        LEFT JOIN response r ON s.id = r.survey_id
        GROUP BY s.id
        ORDER BY s.created_at DESC
    ''').fetchall()
    conn.close()
    return [dict(survey) for survey in surveys]

# Question operations
def get_questions_by_survey(survey_id: int) -> List[Dict]:
    """Get all questions for a survey, ordered by position."""
    conn = get_db()
    questions = conn.execute(
        'SELECT * FROM question WHERE survey_id = ? ORDER BY position',
        (survey_id,)
    ).fetchall()
    conn.close()
    return [dict(q) for q in questions]

def get_questions_by_slug(slug: str) -> List[Dict]:
    """Get all questions for a survey by slug."""
    conn = get_db()
    questions = conn.execute('''
        SELECT q.* FROM question q
        JOIN survey s ON q.survey_id = s.id
        WHERE s.slug = ?
        ORDER BY q.position
    ''', (slug,)).fetchall()
    conn.close()
    return [dict(q) for q in questions]

# Response operations
def insert_response(survey_id: int, question_id: int, content: str, client_meta: str = None) -> int:
    """Insert a new response. Returns response_id."""
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO response (survey_id, question_id, content, client_meta) VALUES (?, ?, ?, ?)',
        (survey_id, question_id, content, client_meta)
    )
    response_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return response_id

def get_responses_by_survey(survey_id: int, question_id: int = None) -> List[Dict]:
    """Get responses for a survey, optionally filtered by question."""
    conn = get_db()
    
    if question_id:
        responses = conn.execute('''
            SELECT r.*, q.prompt as question_prompt
            FROM response r
            JOIN question q ON r.question_id = q.id
            WHERE r.survey_id = ? AND r.question_id = ?
            ORDER BY r.created_at DESC
        ''', (survey_id, question_id)).fetchall()
    else:
        responses = conn.execute('''
            SELECT r.*, q.prompt as question_prompt
            FROM response r
            JOIN question q ON r.question_id = q.id
            WHERE r.survey_id = ?
            ORDER BY r.created_at DESC
        ''', (survey_id,)).fetchall()
    
    conn.close()
    return [dict(r) for r in responses]

def get_respondents_by_survey(survey_id: int) -> List[Dict]:
    """Get unique respondents for a survey with their response info."""
    conn = get_db()
    respondents = conn.execute('''
        SELECT 
            r.client_meta,
            MIN(r.created_at) as first_response,
            MAX(r.created_at) as last_response,
            COUNT(DISTINCT r.question_id) as questions_answered,
            COUNT(r.id) as total_responses
        FROM response r
        WHERE r.survey_id = ?
        GROUP BY r.client_meta
        ORDER BY MIN(r.created_at) DESC
    ''', (survey_id,)).fetchall()
    conn.close()
    return [dict(r) for r in respondents]

def get_responses_by_respondent(survey_id: int, client_meta: str) -> List[Dict]:
    """Get all responses from a specific respondent, organized by question."""
    conn = get_db()
    responses = conn.execute('''
        SELECT r.*, q.prompt as question_prompt, q.position as question_position
        FROM response r
        JOIN question q ON r.question_id = q.id
        WHERE r.survey_id = ? AND r.client_meta = ?
        ORDER BY q.position, r.created_at DESC
    ''', (survey_id, client_meta)).fetchall()
    conn.close()
    return [dict(r) for r in responses]

def get_response_by_id(response_id: int) -> Optional[Dict]:
    """Get a specific response by ID."""
    conn = get_db()
    response = conn.execute(
        'SELECT * FROM response WHERE id = ?', (response_id,)
    ).fetchone()
    conn.close()
    return dict(response) if response else None

def delete_responses_by_survey(survey_id: int) -> int:
    """Delete all responses for a survey. Returns number of deleted responses."""
    conn = get_db()
    cursor = conn.execute('DELETE FROM response WHERE survey_id = ?', (survey_id,))
    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted_count

def get_response_counts_by_question(survey_id: int) -> List[Dict]:
    """Get response counts grouped by question."""
    conn = get_db()
    counts = conn.execute('''
        SELECT q.id, q.prompt, COUNT(r.id) as count
        FROM question q
        LEFT JOIN response r ON q.id = r.question_id
        WHERE q.survey_id = ?
        GROUP BY q.id, q.prompt
        ORDER BY q.position
    ''', (survey_id,)).fetchall()
    conn.close()
    return [dict(c) for c in counts]
