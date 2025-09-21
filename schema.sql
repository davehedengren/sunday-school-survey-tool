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
