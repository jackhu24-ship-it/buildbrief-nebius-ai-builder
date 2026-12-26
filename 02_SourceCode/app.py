import html
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, JSONResponse

from src.nebius_client import DEFAULT_MODEL, SUPPORTED_MODELS, generate_brief, is_mock_mode

load_dotenv()
app = FastAPI(title='BuildBrief - Nebius Token Factory')


def _model_options_html() -> str:
    return ''.join(
        f'<option value="{html.escape(m)}"{" selected" if m == DEFAULT_MODEL else ""}>{html.escape(m)}</option>'
        for m in SUPPORTED_MODELS
    )


def _index_html() -> str:
    mode = 'MOCK MODE (offline dev)' if is_mock_mode() else 'LIVE NEBIUS TOKEN FACTORY'
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>BuildBrief - Nebius Token Factory</title>
<style>
body{{font-family:system-ui,-apple-system,sans-serif;background:#0a0f1d;color:#eef2ff;max-width:920px;margin:0 auto;padding:32px 18px;line-height:1.5}}
.card{{background:#121a30;border:1px solid #25345d;border-radius:14px;padding:22px;margin-bottom:18px}}
.badge{{display:inline-block;padding:4px 10px;border-radius:999px;background:#1d2e5c;color:#7de2d1;font-size:12px;font-weight:600;margin-right:6px}}
textarea,input,select{{width:100%;box-sizing:border-box;padding:10px;margin:6px 0 14px;border-radius:8px;border:1px solid #304273;background:#090d1a;color:#fff}}
button{{padding:10px 18px;border-radius:8px;border:0;background:#14b8a6;color:#062020;font-weight:700;cursor:pointer}}
pre{{white-space:pre-wrap;background:#090d1a;padding:16px;border-radius:10px;border:1px solid #25345d}}
a{{color:#7de2d1}}
</style></head><body>
<div class='card'>
  <span class='badge'>Nebius AI Builder Hackathon</span>
  <span class='badge'>{html.escape(mode)}</span>
  <h1>BuildBrief</h1>
  <p>Turn a raw hackathon idea into a concrete, honest execution brief powered by <b>Nebius Token Factory</b> runtime inference.</p>
  <form method='post' action='/generate'>
    <label>Idea<textarea name='idea' rows='4' maxlength='2000' required placeholder='Example: an AI agent that turns a project idea into a scoped MVP and demo script'></textarea></label>
    <label>Constraints<input name='constraints' maxlength='600' placeholder='Example: free tools only, solo, 3-min demo, no phone number'></label>
    <label>Model (allow-listed)<select name='model'>{_model_options_html()}</select></label>
    <button type='submit'>Generate brief</button>
  </form>
  <p><small><a href='/health'>Health JSON</a> &middot; <a href='/api/models'>Models JSON</a> &middot; Set <code>NEBIUS_API_KEY</code> in <code>.env</code> for live calls.</small></p>
</div></body></html>"""


@app.get('/health')
async def health():
    return {
        'ok': True,
        'service': 'BuildBrief',
        'mock_mode': is_mock_mode(),
        'default_model': DEFAULT_MODEL,
        'models': len(SUPPORTED_MODELS),
    }


@app.get('/api/models')
async def api_models():
    return {'ok': True, 'default_model': DEFAULT_MODEL, 'models': SUPPORTED_MODELS}


@app.get('/', response_class=HTMLResponse)
async def index():
    return _index_html()


@app.post('/generate', response_class=HTMLResponse)
async def generate(idea: str = Form(...), constraints: str = Form(''), model: str = Form('')):
    try:
        out = generate_brief(idea=idea, constraints=constraints, model=model)
    except Exception as e:
        safe_err = html.escape(str(e))
        return HTMLResponse(
            f"<!doctype html><html><head><meta charset='utf-8'><title>BuildBrief Error</title></head>"
            f"<body style='font-family:system-ui;background:#0a0f1d;color:#eef2ff;max-width:900px;margin:32px auto;padding:0 16px'>"
            f"<h1>Error</h1><pre>{safe_err}</pre><p><a href='/' style='color:#7de2d1'>Back</a></p></body></html>",
            status_code=400,
        )
    safe = html.escape(out)
    return HTMLResponse(
        f"<!doctype html><html><head><meta charset='utf-8'><title>BuildBrief Result</title></head>"
        f"<body style='font-family:system-ui;background:#0a0f1d;color:#eef2ff;max-width:900px;margin:32px auto;padding:0 16px'>"
        f"<h1>BuildBrief Result</h1><p><a href='/' style='color:#7de2d1'>Back</a></p>"
        f"<pre style='white-space:pre-wrap;background:#121a30;padding:16px;border-radius:10px;border:1px solid #25345d'>{safe}</pre>"
        f"</body></html>"
    )


@app.post('/api/generate')
async def api_generate(payload: dict):
    idea = str((payload or {}).get('idea', '')).strip()
    constraints = str((payload or {}).get('constraints', '')).strip()
    model = str((payload or {}).get('model', '')).strip()
    if not idea:
        return JSONResponse({'ok': False, 'error': 'idea is required'}, status_code=400)
    try:
        out = generate_brief(idea=idea, constraints=constraints, model=model)
        return {'ok': True, 'mock_mode': is_mock_mode(), 'result': out}
    except Exception as e:
        return JSONResponse({'ok': False, 'error': str(e)}, status_code=400)
