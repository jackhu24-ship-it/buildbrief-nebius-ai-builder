# BuildBrief — Honest Hackathon Execution Planner (Nebius AI Builder Hackathon)

> Solo Entry by **Jack Hu (PHANToM Grid)** · **Built on NVIDIA Accelerated Computing** · Deadline: **2027-03-12 03:00 CST** (`2027-03-11 12:00 PT`) · Prize Pool: **$50,000 Cash** · License: **MIT**

BuildBrief turns any raw hackathon idea and real-world constraints into a concise, grounded execution brief powered by a direct runtime call to **Nebius Token Factory**. It enforces six actionable sections—**MVP, User Flow, Nebius Integration, Risks, 3-Min Demo Script, and Submission Checklist**—with zero fabricated metrics and zero secret exposure.

## Key Features
- **Direct Nebius Token Factory Runtime Call**: OpenAI-compatible client targeting `https://api.tokenfactory.nebius.com/v1/`.
- **Strict Model Allow-List**: Only permits allow-listed open-weight models (`Llama-3.1-8B-Instruct`, `Llama-3.1-70B-Instruct`, `Qwen2.5-72B-Instruct`).
- **XSS-Hardened Web UI + JSON API**: Interactive FastAPI form (`/`, `/generate`) plus `POST /api/generate` and `GET /api/models`.
- **Fail-Closed Honesty**: Missing `NEBIUS_API_KEY` raises an explicit error in live mode (never silently fakes live inference).
- **Zero-Cost Offline Dev**: Explicit `MOCK_MODE=true` enables deterministic unit testing and UI checks before claiming Builder Program credits.

## System Architecture (4 Diagrams + Table 1)

```mermaid
flowchart LR
  User["Builder / Judge Browser"] --> UI["FastAPI UI & REST API"]
  UI --> Val["Length & Allow-List Validation"]
  Val --> Client["Nebius Token Factory Client"]
  Client --> Nebius["Nebius Token Factory API (NVIDIA)"]
  Client --> Mock["Explicit MOCK_MODE (Dev Only)"]
  UI --> Escape["html.escape Output Sanitizer"]
```

```mermaid
sequenceDiagram
  participant U as User
  participant A as BuildBrief FastAPI
  participant N as Nebius Token Factory
  U->>A: POST /generate (idea, constraints, model)
  A->>A: Validate lengths + model allow-list
  alt Live Mode
    A->>N: chat.completions.create()
    N-->>A: Structured Markdown Brief
  else MOCK_MODE=true
    A->>A: Deterministic dev template
  end
  A-->>U: html.escape rendered result
```

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Validating: Submit Idea
  Validating --> Rejected: Empty / Oversized
  Validating --> CallingAPI: Live Mode
  Validating --> MockOutput: MOCK_MODE=true
  CallingAPI --> Rendered: 200 OK
  CallingAPI --> FailClosedError: Missing Key / API Error
  Rendered --> [*]
  FailClosedError --> [*]
  Rejected --> [*]
```

```mermaid
flowchart TD
  Raw["Untrusted Idea / Constraints"] --> Bounds["Idea<=2000, Constraints<=600"]
  Bounds --> Allow["Allow-List Model Check"]
  Allow --> Esc["html.escape on Output & Errors"]
  Esc --> Key["Env-Only NEBIUS_API_KEY"]
```

### Table 1: Resource & Defense Matrix

| Layer | Mechanism | Verification Result |
| :--- | :--- | :--- |
| Input Bounds | `idea <= 2000 chars`, `constraints <= 600 chars`, non-empty check | Verified (`test_input_validation`, `test_api_generate_validation_and_mock`) |
| Model Security | Allow-list blocks untrusted overrides back to default | Verified (`test_defaults_and_allowlist`) |
| XSS Protection | `html.escape` applied to both rendered briefs and error messages | Verified (`test_xss_escaping_on_generate`) |
| Fail-Closed Live Mode | Explicit `RuntimeError` when `NEBIUS_API_KEY` absent | Verified (`test_live_mode_fails_closed_without_key`, `test_api_generate_live_missing_key`) |
| Test Coverage | 8/8 unit, API, and security chaos tests (`0.025s`) | Verified ([`08_AuditReceipts/unittest_suite.log`](./08_AuditReceipts/unittest_suite.log)) |

## Quickstart

```bash
cd 02_SourceCode
pip install -r requirements.txt
MOCK_MODE=true uvicorn app:app --reload --port 8000
# Run automated test & security suite:
python tests/test_buildbrief_suite.py
```

For live inference, copy `.env.example` to `.env`, set `NEBIUS_API_KEY` from the free Nebius Builder Program, and set `MOCK_MODE=false`.

## Verification & Evidence
- **Unit, API & XSS Suite**: `8 / 8 PASS` in `0.025s` (logged in [`08_AuditReceipts/unittest_suite.log`](./08_AuditReceipts/unittest_suite.log)).
- **Chaos Report**: [`09_ChaosReports/CHAOS_TEST_REPORT.md`](./09_ChaosReports/CHAOS_TEST_REPORT.md).
- **Demo Video (2K QHD 1440P, < 3 min)**: [`05_DemoVideo_1440P/buildbrief_demo_1440p.mp4`](./05_DemoVideo_1440P/buildbrief_demo_1440p.mp4) · **YouTube**: https://youtu.be/DY_9RIkSgRg (see [`DEMO_VIDEO_NOTES.md`](./05_DemoVideo_1440P/DEMO_VIDEO_NOTES.md)).

## 10-Drawer Project Map

| Drawer | Contents |
| :--- | :--- |
| [`01_Specs/`](./01_Specs/) | Competition notes, architecture spec, Mermaid diagrams, Table 1 CSV |
| [`02_SourceCode/`](./02_SourceCode/) | FastAPI app, Nebius client, allow-list, automated test suite |
| [`03_CoverImage_16x9/`](./03_CoverImage_16x9/) | 1920x1080 PNG cover image |
| [`04_Slides_PDF/`](./04_Slides_PDF/) | 7-slide 16:9 presentation PDF |
| [`05_DemoVideo_1440P/`](./05_DemoVideo_1440P/) | 2560x1440 30 fps narrated demo MP4 + notes |
| [`06_LiveApp/`](./06_LiveApp/) | Local/hosted live demo instructions |
| [`07_SubmissionPackage/`](./07_SubmissionPackage/) | Devpost fields & submission checklist |
| [`08_AuditReceipts/`](./08_AuditReceipts/) | Automated test logs & SHA-256 receipts |
| [`09_ChaosReports/`](./09_ChaosReports/) | XSS & input-bounds chaos report |
| [`10_Releases/`](./10_Releases/) | Versioned release ZIP archive + checksums |

## Security, Limitations & Roadmap
- **Security**: No credentials in git. All dynamic output and errors are escaped.
- **Current Limitation**: Live `NEBIUS_API_KEY` inference receipt, public GitHub URL, and YouTube link remain to be attached once Builder Program credits are approved.
- **Roadmap**: Claim $25 Token Factory + $25 AI Cloud credits -> record live inference receipt -> deploy demo URL -> publish GitHub + YouTube -> submit before **2027-03-11**.

## Submission & Links
- **Competition**: https://nebiusaibuilderhackathon.devpost.com
- **GitHub Repository (PUBLIC)**: https://github.com/jackhu24-ship-it/buildbrief-nebius-ai-builder
- **Demo Video (YouTube)**: https://youtu.be/DY_9RIkSgRg
- **License**: [MIT](./LICENSE)
- **Maintainer**: Jack Hu (PHANToM Grid)
