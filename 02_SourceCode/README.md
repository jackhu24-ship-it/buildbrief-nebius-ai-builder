# BuildBrief (Nebius AI Builder Hackathon - free route)

Small AI-powered web app that turns a hackathon idea into an execution brief (MVP, risks, demo script, checklist).
It uses **Nebius Token Factory** via an OpenAI-compatible runtime API call.

## Free route (no phone number)
- Hackathon entry is free.
- No phone number required.
- Use Nebius Builder Program free credits (Token Factory / AI Cloud) when available.
- Local UI smoke test can use `MOCK_MODE=true` (offline dev only; real submission/demo should show real Nebius call).

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# set NEBIUS_API_KEY (from Nebius Token Factory / Builder Program)
```

## Run
```powershell
uvicorn app:app --host 0.0.0.0 --port 8090
```
Open http://localhost:8090

## API
- `GET /health`
- `POST /generate` (form: idea, constraints)
- `POST /api/generate` (JSON: {"idea":"...","constraints":"..."})

## Nebius integration
- Runtime inference call goes to Nebius Token Factory (`NEBIUS_BASE_URL`, default `https://api.tokenfactory.nebius.com/v1/`).
- Model configurable by `NEBIUS_MODEL`.

## Notes
- Do not commit `.env` or API keys.
- For submission, provide public repo + demo video + demo URL or run instructions.
