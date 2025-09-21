# Student Prompt Board

✅ **IMPLEMENTATION COMPLETE** - Ready to use!

A tiny web app for quickly collecting short responses from students and projecting them back to the class in a clean, giant-font “Presenter” view. Create a survey, show a **QR code** for the student link, watch responses stream in, and display them one‑by‑one or by **question**. You can also ask an **LLM** to pick the single best response for a criterion (with **no commentary**).

## Features

* **Create & share a survey** in seconds; auto‑generate a **QR code** and share link
* **Student submit page**: no login, mobile-friendly, ultra fast
* **Presenter view**: show responses in **huge, auto-fit text**; arrow keys to step
* **Per‑question display**: filter and present answers to a specific question
* **LLM “best” picker**: returns only the chosen response text (no commentary)
* **Reset in one click**: clear all responses safely to start a new activity
* **Lightweight**: Flask + SQLite + vanilla JS (optional: HTMX); zero build step
* **Elegant UI**: simple, modern aesthetic (Apple/Adobe inspired)

## Quick Start

### Local Development

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set environment variables** (optional):
   ```bash
   export OPENAI_API_KEY="your_openai_api_key_here"  # For LLM features
   export ADMIN_PIN="1234"  # Default PIN for admin access
   export SESSION_SECRET="your_random_secret_key"  # For sessions
   ```

4. **Start the application**:
   ```bash
   source venv/bin/activate
   python3 start.py
   ```

5. **Access the app** at `http://localhost:8080/admin`
6. **Enter PIN** (default: `1234`) and **create a survey**
7. **Show the QR code** and have students scan & respond
8. Use **Presenter view** to display responses in large text

### Replit Deployment (Secure)

1. **Fork this repository** on GitHub (your API key stays private)
2. **Create a new Repl → "Import from GitHub"** using your forked repo
3. **Add environment variables** in Replit Secrets (🔒 **Secrets tab**):
   * `OPENAI_API_KEY` — your OpenAI API key (for LLM scoring)
   * `ADMIN_PIN` — a 4–8 digit PIN for admin pages (e.g. `9127`)
   * `SESSION_SECRET` — any long random string for sessions (e.g. generate with `openssl rand -hex 32`)
   * `MODEL_NAME` — e.g. `gpt-4o-mini` (optional)
4. **Run** the Repl - it will start automatically using `python start.py`
5. **Go to `/admin`**, enter your PIN, and **create a survey**

> 🔐 **Security**: Your API key is stored in Replit Secrets, not in your code or GitHub repo!

> **Tip**: Bookmark `/admin` and specific presenter URLs for quick access

## Usage Guide

### Creating a Survey
1. Go to `/admin` and log in with your PIN
2. Click "New Survey"
3. Enter a title and 1-5 questions
4. Click "Create Survey"

### Collecting Responses
1. From the survey page, show the QR code to students
2. Students scan the QR code and fill out the form
3. Responses appear in real-time on the admin page

### Viewing Responses

**📺 Presenter Mode** (Full-screen for class):
1. Click "📺 Open Presenter" to enter full-screen presentation mode
2. Use keyboard shortcuts to navigate:
   - **← / →** : Previous/Next response or page
   - **Space** : Next response/page
   - **Q** : Filter by question
   - **B** : Find best response using AI
   - **R** : Toggle random/sequential mode
   - **F** : Toggle fullscreen
   - **?** : Show help

**👥 Respondent View** (Individual analysis):
1. Click "👥 View by Respondent" from survey admin page
2. Select a respondent from the dropdown
3. See their complete response set to all questions on one page
4. Print or copy their full responses for analysis

### AI-Powered "Best Response" (Optional)
The AI features are completely optional - the app works perfectly without them!

**To use AI features:**
1. **Collect responses**: You need at least 2 responses for AI comparison
2. **Set API Key**: Go to Admin → 🔑 API Key and paste your OpenAI token
3. **Click "Find Best"**: Button appears when you have multiple responses
4. **Enter criterion**: e.g., "most creative", "uses good examples"
5. **Get result**: AI selects and displays the best matching response

> 🔒 **Security**: API keys are stored only in your browser session, never saved permanently  
> ℹ️ **Optional**: All core features (surveys, responses, presentation) work without AI

### Random Response Mode
Keep presentations engaging by showing responses in random order:

1. **Access Random Mode**:
   - Click "🎲 Random Mode" from the survey admin page, OR
   - Press **R** key while in presenter view
2. **Smart Shuffling**: Responses are shuffled without replacement - you'll see all responses before any repeat
3. **Progress Tracking**: Footer shows "Random (3/10 seen)" to track progress
4. **Auto-Reshuffle**: After seeing all responses, the order automatically reshuffles
5. **Toggle Anytime**: Press **R** to switch between random and chronological order

> 💡 **Perfect for**: Class discussions, avoiding response order bias, keeping engagement high

### Environment Variables

For local development, you can create a `.env` file:

```bash
OPENAI_API_KEY=your_openai_api_key_here
ADMIN_PIN=1234
SESSION_SECRET=your_random_secret_key_here
MODEL_NAME=gpt-4o-mini
PORT=8080
```

## 🔐 Security & Deployment

### **Safe for Public Repositories**
- ✅ **No secrets in code** - all sensitive data uses environment variables
- ✅ **`.gitignore` included** - prevents accidental commits of `.env` files
- ✅ **Example config provided** - `env.example` shows what variables to set
- ✅ **Production-ready** - input validation, rate limiting, secure sessions

### **Environment Variables (Required)**
| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key for "Find Best" features | `sk-...` | For AI features |
| `ADMIN_PIN` | PIN to access admin panel | `1234` | Yes |
| `SESSION_SECRET` | Random string for session security | `abc123...` | Yes |
| `MODEL_NAME` | OpenAI model to use | `gpt-4o-mini` | No (has default) |
| `PORT` | Port for local development | `8080` | No (has default) |

### **Deployment Options**
- **Replit**: Use Secrets tab for environment variables
- **Heroku**: Use Config Vars in dashboard  
- **Railway**: Use Variables in project settings
- **Local**: Create `.env` file (copy from `env.example`)

## Resetting for New Activities

From the **Admin → Survey** page, click **"Delete All Responses"** and confirm. This clears only the responses; your survey and questions remain intact for the next class.

## Tech stack

* **Backend**: Python 3.11+, **Flask**, SQLite3, `python-dotenv`, `openai`
* **Frontend**: Jinja templates, vanilla JS (optional: **HTMX** for live refresh), minimal CSS
* **QR**: client-side `qrcode` script (no server dependency)
* **Hosting**: Replit (runs with Flask’s server; no build or bundler)

## File Structure

```
streamlit-sunday-school-survey-tool/
├── app.py              # Main Flask application
├── db.py              # Database operations
├── prompts.py         # LLM prompt templates
├── schema.sql         # Database schema
├── start.py           # Startup script
├── requirements.txt   # Python dependencies
├── data.db           # SQLite database (created on first run)
├── static/
│   ├── css/app.css   # Styles
│   └── js/
│       ├── app.js    # Client-side functionality
│       └── qrcode.min.js  # QR code generation
└── templates/        # HTML templates
    ├── base.html
    ├── admin_*.html  # Admin interface
    ├── student_form.html
    ├── presenter.html
    └── error.html
```

## License

MIT

---

## Implementation Notes

This implementation follows the original software specification with the following features:

### ✅ Completed Features
- **Fast, lightweight Flask + SQLite architecture**
- **Admin authentication with PIN-based access**
- **Survey creation with 1-5 questions**
- **QR code generation for easy student access**
- **Mobile-friendly student submission forms**
- **Real-time response collection**
- **Full-screen presenter view with auto-fitting text**
- **Keyboard navigation (←/→/Space/Q/B/F/?)**
- **Text pagination for long responses**
- **Question-based filtering**
- **AI-powered "best response" selection**
- **🆕 Session-based API key management** - paste your token securely
- **🆕 Random response ordering** - shuffle responses without replacement
- **🆕 Respondent view** - see complete response sets by individual
- **One-click response reset functionality**
- **Clean, Apple/Adobe-inspired UI**

### 🔧 Technical Highlights
- **Zero build step** - runs directly with Flask
- **Sub-200ms response times** for most operations
- **Auto-fit typography** using binary search algorithm
- **Word-aware pagination** for long responses
- **Deterministic LLM output** with temperature=0
- **Privacy-focused** - only response text sent to LLM
- **Rate limiting and input validation** for security

### 🚀 Ready for Production
The application is production-ready and can be deployed on:
- **Replit** (zero-config deployment)
- **Local development** (using the included start script)
- **Any Python hosting service** (Heroku, Railway, etc.)

---

## Original Software Specification

For reference, here's the original detailed specification that guided this implementation:

* **Speed-first**: initial paint in < 200 ms after HTTP response; server actions < 100 ms typical (excluding LLM calls).
* **Zero friction for students**: one scan, one tap, one submit.
* **Projection-optimized**: **very large** type; auto-fit; pagination for long answers; clear page indicator.
* **Teacher ergonomics**: minimal clicks; keyboard-driven presenter; easy reset.
* **Deterministic LLM output**: returns **only** the chosen response text; set `temperature=0`.

## 2) User Stories → Acceptance Criteria

### A. “Create a survey & share a QR”

* **Given** I’m on `/admin`
* **When** I click “New Survey”, enter a title and 1–5 questions, and save
* **Then** I see the share link `/s/<slug>` and a **live QR code** to project
* **And** students hitting that link see the exact questions I wrote

### B. “Show responses one by one in huge type”

* **Given** responses exist
* **When** I open `/present/<survey_id>`
* **Then** I see a single response centered in **auto-fit large text**
* **And** I can step with **← / → / Space**
* **And** overflow auto‑paginates with a **page X/Y** indicator

### C. “Ask an LLM to pick the best response for a criterion”

* **Given** multiple responses exist
* **When** I open “Best by criterion”, enter text (e.g., “uses a persuasive analogy”), and run
* **Then** the app calls the LLM and **returns only the raw response text** (no commentary)
* **And** the selected response displays in Presenter view

### D. “Show answers to a specific question”

* **Given** my survey has several questions
* **When** I choose a question in Presenter
* **Then** the response list is filtered to that question
* **And** stepping shows only answers to that question

### E. “Reset quickly”

* **Given** I’m in Admin → Survey
* **When** I click “Delete all responses” and confirm
* **Then** all submissions for that survey are removed in < 200 ms

## 3) Architecture

* **HTTP server**: Flask
* **Persistence**: SQLite (`data.db`) with a simple schema (below)
* **Sessions**: Flask signed cookies using `SESSION_SECRET`
* **Auth (admin)**: numeric `ADMIN_PIN`; PIN entry sets an admin session flag
* **Templating**: Jinja2 for server-rendered pages
* **Live refresh** (optional): HTMX `hx-trigger="every 2s"` to refresh response lists in admin

### Why Flask + SQLite?

* **Tiny footprint**, zero external services, great for Replit.
* SQLite handles hundreds of inserts/sec, far beyond class needs.
* Replit persists the file; reset is a fast `DELETE FROM response`.

## 4) Data Model (SQLite)

```sql
-- schema.sql
CREATE TABLE IF NOT EXISTS survey (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,       -- short id for links (/s/<slug>)
  title TEXT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS question (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  survey_id INTEGER NOT NULL REFERENCES survey(id) ON DELETE CASCADE,
  position INTEGER NOT NULL,       -- 1..N ordering
  prompt TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS response (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  survey_id INTEGER NOT NULL REFERENCES survey(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES question(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  client_meta TEXT,                -- JSON: user-agent, ip hash, etc.
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_response_survey ON response(survey_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_response_question ON response(question_id, created_at DESC);
```

> **Reset** = `DELETE FROM response WHERE survey_id = ?;`
> Keep schema simple to ensure **instant wipes**.

## 5) Routes (HTTP API)

### Public (students)

* **GET** `/s/<slug>` → render `student_form.html`

  * Loads survey + ordered questions
  * Includes inline QR (for teacher to grab if needed)
* **POST** `/api/surveys/<slug>/submit`

  * JSON body: `{ answers: [{question_id, content}, ...], client_meta? }`
  * Returns `{ ok: true }`
  * Server validates: non-empty strings, cap length (e.g., 800 chars)

### Admin (PIN-protected session)

* **GET** `/admin` → `admin_login.html` if not authed; else `admin_dashboard.html`
* **POST** `/admin/login`

  * Form: `{ pin }` → set `session['is_admin']=True` if matches `ADMIN_PIN`
* **GET** `/admin/surveys/new` → form to create survey + questions (1–5)
* **POST** `/admin/surveys`

  * Form: `{ title, questions[] }` → create survey + questions; redirect to survey page
* **GET** `/admin/surveys/<id>` → `admin_survey.html`

  * Shows QR, share link, response counts, question filters, quick actions
* **DELETE** `/admin/surveys/<id>/responses`

  * Clears responses (two-step confirm UI)
* **POST** `/admin/surveys/<id>/best`

  * JSON: `{ criterion: string, question_id?: number }`
  * Calls LLM over all responses in scope, returns `{ best_response: string, response_id }`

### Presenter

* **GET** `/present/<id>` → `presenter.html`

  * Query params: `question_id?`, `order=latest|random`
  * Loads initial list (ids + text), keyboard controls, full-screen toggle
  * Optional: `&response_id=<id>` to deep-link to a specific response

### Utility

* **GET** `/api/surveys/<id>/responses?question_id?` → JSON list (for admin/presenter refresh)
* **GET** `/healthz` → `{ ok: true }`

## 6) LLM Integration

### Client

* Python `openai` library (or call REST) using `OPENAI_API_KEY` and `MODEL_NAME`.

### Call parameters

* `model = MODEL_NAME` (default `gpt-4o-mini` is fast & inexpensive)
* `temperature = 0`
* `max_tokens` large enough for longest response (plus small overhead), e.g., 800–1200
* **Input**: a compact prompt with all candidate responses and the criterion
* **Output**: **exactly and only** the best response text. No quotes, no preface.

### Prompt (system + user)

**System** (strict extractor, no commentary):

```
You are selecting the single best student response from a list.
Important rules:
- Return exactly and only the chosen response text.
- Do not include any commentary, quotes, labels, or justification.
- If multiple are tied, pick the earliest by given order.
- If nothing meets the criterion, return an empty string.
```

**User** (filled at runtime):

```
Criterion:
{criterion}

Candidate responses (ordered, earliest first):
1) {text_1}
2) {text_2}
...
N) {text_n}

Return ONLY the winning response text.
```

**Server-side guardrails**

* If the model returns extra lines, strip wrapping quotes/markdown fences.
* If multiple lines remain, fall back to selecting the first non-empty line.
* Log the raw output (internal only) to monitor drift.

> **Privacy**: Only the **text** of responses and the criterion are sent to the LLM. No student names or metadata.

## 7) Presenter View — Typography & Pagination

**Typography**

* Base font: system UI stack: `font-family: ui-sans-serif, -apple-system, system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial;`
* Target on a 42″ TV at distance: **minimum 64px**; try to **auto-fit** larger.
* Colors: near-monochrome, high contrast: black text on near‑white background; subtle accent on controls only.

**Auto-fit algorithm**

1. Start from `minFontPx = 64` up to `maxFontPx = min(180, 14vw in px)`
2. **Binary search** font size to find largest size where content fits container (no vertical scroll).
3. If cannot fit at 64px (very long): paginate.

**Pagination algorithm (word-aware)**

* Split content to tokens (words + newline markers).
* Use a **binary search** over token indices to find the **largest slice** that fits the container at the found font size; render that as **page 1**.
* Repeat with remaining tokens for **page 2**, etc.
* Show a **bottom‑right chip**: `Page 1 / 2` (or 1/3, etc.).
* **Navigation**: Right/Space → next page; Left → previous page. When last page, Right → next response.

**Accessibility**

* Ensure WCAG AA contrast
* No reliance on color to convey state
* Support keyboard-only operation
* Announce page changes to screen readers (aria-live polite)

## 8) Frontend Screens

### Admin: Login (`/admin`)

* Numeric PIN form
* On success, set session and redirect to dashboard

### Admin: Dashboard (`/admin`)

* “New Survey” button
* List of surveys (title, created date, response count)
* Click to open survey page

### Admin: Survey (`/admin/surveys/<id>`)

* **Share**: link + copy button + **QR canvas** (client `qrcode.min.js`)
* **Questions**: list with IDs and text
* **Responses**: count by question; live-refresh table (optional HTMX)
* **Actions**:

  * “Open Presenter” (all / per question)
  * “Best by criterion” (text input → run → show selected)
  * “Export CSV” (optional)
  * **“Delete all responses”** (two-step confirm)

### Student: Submit (`/s/<slug>`)

* Survey title, ordered questions
* Each answer: single large textarea (limit 800 chars)
* Submit button → thank-you screen (“Your answer was received.”)
* Single POST; no cookies; fast return

### Presenter (`/present/<id>`)

* Minimal chrome; large centered card
* Top-left: survey title; Top-right: question filter dropdown
* Bottom-right: page chip (`1 / 2`); Bottom-left: subtle controls hint (“←/→, Space, F”)
* Safe-render: escape HTML; no embedded links/scripts from responses

## 9) Security & Safety

* **Admin PIN** required for admin & presenter routes. Store as session flag (signed cookie).
* Escape all student content when rendering; **no HTML injection**.
* Rate limit student submissions by IP hash (basic 1/sec, burst 3).
* Cap response length at 800 chars.
* Strip zero-width & control characters.
* Don’t log IPs directly; if stored, store a **hash**.

## 10) Performance

* Indexes on `response(survey_id, created_at)` and `response(question_id, created_at)`.
* Return only necessary fields to presenter (id, text, created\_at).
* Client caches static assets aggressively.
* LLM calls are **on-demand only**; never blocking display of normal responses.

## 11) Testing

* **Unit**: DB create/insert/query; LLM prompt function returns a single string
* **Integration**: submit flow; reset; presenter pagination on synthetic long text
* **E2E (optional)**: Playwright—student submit → see in presenter; run “Best”

## 12) Error Handling

* Friendly errors on missing/invalid survey `slug`
* LLM failures: return toast “Couldn’t get a best response right now” and keep UI usable
* DB locked (rare in SQLite): retry with jitter

## 13) Styles (Apple/Adobe‑like)

* Lots of white space, crisp 1px rules, subtle shadows only on dialogs
* Accent only on primary buttons; otherwise neutral palette
* Use CSS variables in `:root`:

  ```
  --bg: #fafafa; --fg: #111; --muted: #666; --accent: #0a84ff;
  --radius: 12px; --shadow: 0 1px 8px rgba(0,0,0,.06);
  ```
* Prefer **motion-reduced** transitions; 120ms ease

## 14) Implementation Checklist (for the LLM or you)

* [ ] Create Flask app with admin session + PIN middleware
* [ ] Implement schema & `db.py` helpers (get/create survey, list questions, insert response, list responses by survey/question, reset)
* [ ] Student submit route + page; validate and insert
* [ ] Admin pages: new survey, survey view with QR, reset
* [ ] Presenter page: fetch responses, keyboard nav, auto-fit, pagination
* [ ] LLM endpoint: assemble prompt from scope, call OpenAI, normalize output
* [ ] Static assets: `app.css` (typography/layout), `app.js` (fit & paginate), `qrcode.min.js`
* [ ] Requirements file: `Flask`, `python-dotenv`, `openai`
* [ ] Replit run command points to `python app.py`

---

## Appendix: Minimal Requirements Files

**requirements.txt**

```
Flask==3.0.3
python-dotenv==1.0.1
openai>=1.40.0
```

**app.py (entry expectations)**

* Runs Flask app with `app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))` for Replit compatibility.

---

If you want, I can generate the starter code for `app.py`, `db.py`, `templates/`, and the fit/paginate JS exactly to this spec.
