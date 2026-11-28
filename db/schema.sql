-- Rafiqa database schema (draft). Review with the team before use.
CREATE TABLE mothers (
  mother_id      SERIAL PRIMARY KEY,
  email          TEXT UNIQUE NOT NULL,
  password_hash  TEXT NOT NULL,
  created_at     TIMESTAMPTZ DEFAULT now(),
  deleted_at     TIMESTAMPTZ
);

CREATE TABLE mother_profiles (
  mother_id        INT PRIMARY KEY REFERENCES mothers ON DELETE CASCADE,
  delivery_date    DATE NOT NULL,
  delivery_type    TEXT,          -- optional
  first_child      BOOLEAN,       -- optional
  feeding_type     TEXT,          -- optional
  support_level    TEXT NOT NULL, -- always / sometimes / rarely
  support_topics   TEXT[] NOT NULL,
  restrictions     TEXT,          -- optional, sensitive
  consent_version  TEXT NOT NULL,
  consent_at       TIMESTAMPTZ NOT NULL
);

CREATE TABLE daily_checkins (
  checkin_id    SERIAL PRIMARY KEY,
  mother_id     INT REFERENCES mothers ON DELETE CASCADE,
  checkin_date  DATE NOT NULL,
  mood          SMALLINT CHECK (mood BETWEEN 1 AND 5),
  energy        SMALLINT CHECK (energy BETWEEN 1 AND 5),
  sleep_hours   NUMERIC(3,1) CHECK (sleep_hours BETWEEN 0 AND 24),
  stress        SMALLINT CHECK (stress BETWEEN 1 AND 5),
  loneliness    SMALLINT CHECK (loneliness BETWEEN 1 AND 5),
  pain          SMALLINT CHECK (pain BETWEEN 0 AND 10),
  main_issue    TEXT,
  note          TEXT,             -- sensitive: restrict access, encrypt
  UNIQUE (mother_id, checkin_date)
);

CREATE TABLE recommendations (
  recommendation_id SERIAL PRIMARY KEY,
  category          TEXT NOT NULL, -- rest / emotional / social / educational
  content_ar        TEXT NOT NULL,
  tags              TEXT[],
  eligibility_rules JSONB,
  status            TEXT DEFAULT 'draft', -- draft / approved
  reviewed_by       TEXT,
  reviewed_at       DATE
);

CREATE TABLE recommendation_history (
  history_id        SERIAL PRIMARY KEY,
  mother_id         INT REFERENCES mothers ON DELETE CASCADE,
  recommendation_id INT REFERENCES recommendations,
  shown_at          TIMESTAMPTZ DEFAULT now(),
  rank              SMALLINT,
  reason_text       TEXT,
  engine_version    TEXT
);

CREATE TABLE recommendation_feedback (
  history_id  INT PRIMARY KEY REFERENCES recommendation_history ON DELETE CASCADE,
  tried       BOOLEAN,
  helpful     SMALLINT CHECK (helpful BETWEEN 1 AND 5),
  suitable    BOOLEAN,
  reason      TEXT,
  rated_at    TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE epds_responses (
  response_id  SERIAL PRIMARY KEY,
  mother_id    INT REFERENCES mothers ON DELETE CASCADE,
  answers      SMALLINT[10] NOT NULL, -- scored values 0-3, reverse scoring already applied
  total_score  SMALLINT NOT NULL,
  item10_flag  BOOLEAN NOT NULL,
  taken_at     TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE safety_events (
  event_id      SERIAL PRIMARY KEY,
  mother_id     INT REFERENCES mothers ON DELETE CASCADE,
  trigger_type  TEXT NOT NULL,   -- epds_item10 / epds_cutoff
  action_shown  TEXT NOT NULL,
  created_at    TIMESTAMPTZ DEFAULT now()
);
