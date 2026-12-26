# Live App & Judge Testing Access (BuildBrief)

- **Local Demo (offline dev)**: Run `MOCK_MODE=true uvicorn app:app --port 8000` in `02_SourceCode/` and open `http://127.0.0.1:8000/`.
- **Live Nebius Token Factory Mode**: Copy `.env.example` to `.env`, set `NEBIUS_API_KEY` (from free Builder Program credits), set `MOCK_MODE=false`, and restart.
- **Health Check**: `GET /health` -> `{"ok": true, "service": "BuildBrief", "models": 3}`.
- **Status**: Local app & API verified; public hosted demo URL & live Nebius receipt pending Builder Program API key activation.
