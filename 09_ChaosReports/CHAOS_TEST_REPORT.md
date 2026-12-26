# BuildBrief Chaos & Security Test Report

- Executed: `2026-12-27`
- Suite: `02_SourceCode/tests/test_buildbrief_suite.py`
- Result: **8 / 8 PASS (`0.025s`)**

## Scenarios Tested
1. **Reflected XSS Injection**: `<script>alert("xss")</script>` submitted via `POST /generate` -> Verified escaped as `&lt;script&gt;` in rendered HTML response.
2. **Model Allow-List Bypass**: `get_model("evil/untrusted-model")` -> Rejected and clamped to `meta-llama/Meta-Llama-3.1-8B-Instruct`.
3. **Oversized Payloads**: `idea` > 2000 chars and `constraints` > 600 chars rejected with `ValueError` / HTTP `400`.
4. **Empty Input**: Whitespace-only idea rejected with HTTP `400`.
5. **Fail-Closed Without Credentials**: With `MOCK_MODE=false` and no `NEBIUS_API_KEY`, both `generate_brief()` and `POST /api/generate` fail closed explicitly (HTTP `400`), never silently spoofing live inference.
