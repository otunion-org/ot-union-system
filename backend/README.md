# Backend development

Requires Python 3.11 or newer.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/health` or `http://127.0.0.1:8000/docs`.

## Limitations
- No database is connected yet.
- Authentication and authorization are not implemented yet.
- Do not enter or upload real member data.
- Development only; not ready for public deployment.
