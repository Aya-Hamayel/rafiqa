# Rafiqa (رفيقة)

A supportive mobile app for mothers in the first months after birth. Mothers log mood, energy and sleep daily, see their trends, and get 2-3 personalised, explainable suggestions. A separate safety path handles the EPDS questionnaire and points mothers to professional help when needed.

> Rafiqa is a support tool. It does not diagnose or treat. The AI never decides a mother's mental state.

Graduation project, Birzeit University, 2026/2027.

## Repository structure

```
rafiqa/
├── backend/          FastAPI backend (API, analysis, rule-based engine, safety rules)
│   ├── app/
│   │   ├── main.py           API entry point
│   │   ├── services/         analysis.py, rules.py, safety.py
│   │   └── routers/          (add routers here as the API grows)
│   └── tests/                pytest tests
├── ml/               Data and machine learning
│   ├── generate_synthetic.py Simulated data for development (NOT real data)
│   ├── train_ranker.py       Train and compare rankers against the rule-based baseline
│   ├── data/                 Local data (git-ignored)
│   └── models/               Saved models (git-ignored)
├── mobile/           Flutter app (see mobile/README.md)
├── catalog/          Recommendation catalog (drafts, need specialist review)
├── db/schema.sql     PostgreSQL schema (draft)
├── docs/             Project documents
└── docker-compose.yml
```

## Quick start

Backend tests:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
uvicorn app.main:app --reload     # http://localhost:8000/docs
```

ML pipeline (synthetic data):

```bash
cd ml
pip install -r requirements.txt
python generate_synthetic.py
python train_ranker.py
```

Database and backend with Docker:

```bash
cp .env.example .env     # then edit the values
docker compose up --build
```

## Rules for the team

- **Keep this repository private.** Never commit real participant data, `.env` files, or keys.
- Work on branches: `main` (stable), `dev` (integration), `feature/<name>` (your work). Open a pull request into `dev`, and the other member reviews it.
- Synthetic data only proves the pipeline works. Any claim about real mothers needs real, consented data and ethical approval.
- Recommendation texts and safety thresholds (sleep cutoffs, EPDS cutoff) are placeholders until reviewed by a specialist.
