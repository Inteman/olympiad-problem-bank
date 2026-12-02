# Olympiad Bank — Bilingual Mathematics Practice

Maintainer: Intesher Alam Manam (`Inteman`).

An AI-assisted educational backend starter for bilingual mathematics practice. Designed as a potential future integration with Pihatch; not currently integrated. A public static practice demo is available; the Python API itself is not deployed. The owner should review, modify and understand the implementation before claiming it as personal work.

## Quick start (Python 3.10+)

```sh
cd olympiad-problem-bank
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app:create_app --factory --reload
```

Open http://127.0.0.1:8000/docs for interactive API documentation.

## Data model

Topics 1—many problems; users 1—many attempts; problems 1—many attempts. Foreign keys and indexes are defined in schema.sql. Database file defaults to problems.db (override with PROBLEM_BANK_DB).

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Health check |
| POST | /problems | Create bilingual problem |
| GET | /problems | Filter topic, difficulty (1–5), keyword q, limit and offset |
| GET | /problems/random | Random matching problem |
| GET | /problems/{problem_id} | Retrieve by ID |
| POST | /students | Create local student alias |
| POST | /students/{student_id}/attempts | Record self-reported attempt |
| GET | /students/{student_id}/progress | Attempt count and distinct solved count |
| GET | /students/{student_id}/next | Recommend unsolved practice |

```sh
curl 'http://127.0.0.1:8000/problems?topic=number%20theory&difficulty=2'
curl -X POST http://127.0.0.1:8000/students -H 'Content-Type: application/json' -d '{"alias":"learner"}'
curl -X POST http://127.0.0.1:8000/students/1/attempts -H 'Content-Type: application/json' -d '{"problem_id":1,"solved":true}'
curl http://127.0.0.1:8000/students/1/next
```

## Recommendation logic

Start at level 1. After a successful attempt, increase the last attempted difficulty by one; after failure, decrease by one. Clamp to 1–5 and select the nearest available unsolved problem. Optional topic scopes both history and recommendations. This is a simple heuristic, not validated adaptive learning or AI.

## Testing

Run `python -m pytest -q`. Tests use temporary databases and cover filtering, bilingual search, validation, missing records, recommendations and persistence.

## Dataset and limitations

The seed contains eight AI-generated illustrative practice questions; they are not attributed to competitions or to Intesher. Review their translations and difficulty labels. Replace or expand with 20–30 authorized problems and accurate source attribution. No real student data is included. This is a local prototype: no authentication, authorization, rate limiting or production privacy protections. Do not expose write endpoints or student data publicly before implementing these protections. Attempts are self-reported, not automatically graded. SQLite random ordering and substring search are suitable for small datasets only.

## Next steps for the maintainer

- Add authorized original or translated problems with provenance.
- Add authentication, educator permissions and privacy controls.
- Add solution checking, tests for edge cases and CI.
- Document personal contributions and technical decisions.
- Evaluate recommendations with consenting learners before claiming educational impact.

## Browser demo

https://inteman.github.io/olympiad-problem-bank/

The static demo uses the same eight illustrative questions, English hints and worked solutions. Filters and recommendations run in JavaScript; attempts are self-reported and persisted in localStorage on the current browser only. No live API requests, accounts or student data collection. The FastAPI backend remains a separate local prototype. Both are AI-assisted starter implementations, not evidence of independent authorship.
