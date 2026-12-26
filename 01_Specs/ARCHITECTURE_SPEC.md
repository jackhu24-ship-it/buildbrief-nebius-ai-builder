# Architecture Spec (Draft)

## Project
- Name: BuildBrief
- Track: Open (best fit: Apps & agents / Coding agents helper)
- Goal: Turn a hackathon idea into an execution brief using Nebius Token Factory runtime inference.

## Nebius integration
- Product: Nebius Token Factory (required runtime API call)
- Endpoint: OpenAI-compatible `https://api.tokenfactory.nebius.com/v1/`
- Env: `NEBIUS_API_KEY`, `NEBIUS_MODEL`

## MVP
- Web form: idea + constraints
- Backend calls Nebius Token Factory
- Returns markdown brief: MVP, user flow, Nebius integration, risks, demo script, submission checklist

## Free route
- No phone number.
- No paid entry.
- Use free Nebius Builder Program credits.
