import os
from openai import OpenAI

DEFAULT_BASE_URL = 'https://api.tokenfactory.nebius.com/v1/'
DEFAULT_MODEL = 'meta-llama/Meta-Llama-3.1-8B-Instruct'
SUPPORTED_MODELS = [
    'meta-llama/Meta-Llama-3.1-8B-Instruct',
    'meta-llama/Meta-Llama-3.1-70B-Instruct',
    'Qwen/Qwen2.5-72B-Instruct',
]


def is_mock_mode() -> bool:
    return os.getenv('MOCK_MODE', 'false').lower() == 'true'


def get_client() -> OpenAI:
    api_key = os.getenv('NEBIUS_API_KEY', '').strip()
    base_url = os.getenv('NEBIUS_BASE_URL', DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
    if not api_key:
        raise RuntimeError('NEBIUS_API_KEY is missing. Set it in .env (free Builder Program credits).')
    return OpenAI(api_key=api_key, base_url=base_url)


def get_model(override: str = '') -> str:
    candidate = (override or '').strip()
    if candidate in SUPPORTED_MODELS:
        return candidate
    return os.getenv('NEBIUS_MODEL', DEFAULT_MODEL).strip() or DEFAULT_MODEL


def validate_inputs(idea: str, constraints: str = '') -> tuple[str, str]:
    clean_idea = (idea or '').strip()
    clean_constraints = (constraints or '').strip()
    if not clean_idea:
        raise ValueError('idea is required')
    if len(clean_idea) > 2000:
        raise ValueError('idea exceeds 2000 characters')
    if len(clean_constraints) > 600:
        raise ValueError('constraints exceeds 600 characters')
    return clean_idea, clean_constraints


def generate_brief(idea: str, constraints: str = '', model: str = '') -> str:
    clean_idea, clean_constraints = validate_inputs(idea, constraints)
    selected_model = get_model(model)

    if is_mock_mode():
        c_line = clean_constraints or 'none specified'
        return (
            f'# BuildBrief Execution Plan (MOCK MODE)\n\n'
            f'**Model Target:** `{selected_model}` (Nebius Token Factory)\n\n'
            f'## MVP\n'
            f'- Build one focused web app implementing: **{clean_idea}**\n'
            f'- Wire a single runtime API call to Nebius Token Factory (`{DEFAULT_BASE_URL}`).\n'
            f'- Keep setup zero-cost with clear `.env.example` and deterministic offline fallback for unit tests.\n\n'
            f'## User Flow\n'
            f'1. User enters project idea and constraints ({c_line}).\n'
            f'2. Backend validates length/format and calls Nebius Token Factory.\n'
            f'3. UI renders the structured markdown brief with copy/download actions.\n\n'
            f'## Nebius Integration\n'
            f'- Runtime inference via OpenAI-compatible client pointed at `NEBIUS_BASE_URL`.\n'
            f'- Model selection strictly constrained to allow-listed Nebius models.\n\n'
            f'## Risks\n'
            f'- Missing live `NEBIUS_API_KEY` verification receipt prior to final submission.\n'
            f'- Scope creep beyond a 3-minute hackathon demo.\n\n'
            f'## 3-Min Demo Script\n'
            f'- 0:00–0:30: Problem statement and solo-builder constraints.\n'
            f'- 0:30–1:45: Live input -> Nebius Token Factory output -> download brief.\n'
            f'- 1:45–2:40: Architecture, chaos/XSS tests, and repository walkthrough.\n\n'
            f'## Submission Checklist\n'
            f'- [ ] Public GitHub repo with MIT license\n'
            f'- [ ] Live demo URL + real Nebius API receipt\n'
            f'- [ ] Public YouTube video (< 3 min)\n'
        )

    client = get_client()
    prompt = f"""You are BuildBrief, an assistant that turns a hackathon idea into an execution brief.
Return concise markdown with sections: MVP, User Flow, Nebius Integration, Risks, 3-Min Demo Script, Submission Checklist.
Idea: {clean_idea}
Constraints: {clean_constraints or 'none'}
Rules: be practical, no fake metrics, no phone-number requirement."""
    resp = client.chat.completions.create(
        model=selected_model,
        messages=[
            {'role': 'system', 'content': 'You produce concise, honest hackathon build briefs.'},
            {'role': 'user', 'content': prompt},
        ],
        temperature=0.4,
    )
    return resp.choices[0].message.content or '(empty response)'
