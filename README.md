# Email Triage OpenEnv Environment

An OpenEnv environment where an AI agent learns to triage emails —
classifying urgency, setting priority, and drafting replies.

## Motivation
Email triage is a task every professional does daily. This environment
trains agents to handle a realistic inbox across three difficulty levels.

## Action Space
| Field | Type | Description |
|-------|------|-------------|
| label | string | `urgent`, `normal`, or `spam` |
| priority | int | 1 (highest) to 5 (lowest) |
| reply_draft | string | Optional reply email text |

## Observation Space
| Field | Type | Description |
|-------|------|-------------|
| subject | string | Email subject |
| body | string | Email body |
| sender | string | Sender address |
| task_level | string | `easy`, `medium`, or `hard` |
| step | int | Current step number |
| score | float | Running score 0.0–1.0 |

## Tasks
- **Easy**: Classify the email label only (urgent/normal/spam)
- **Medium**: Classify + set correct priority 1–5
- **Hard**: Classify + prioritize + write a relevant reply

## Reward Function
- Label correct: +0.5
- Label close (urgent↔normal): +0.2 partial
- Priority exact: +0.3, off by 1: +0.15
- Reply quality (hard only): up to +0.2 based on keyword match

## Setup
```bash
pip install "openenv-core[core]>=0.2.1" openai fastapi uvicorn
OPENAI_API_KEY=your_key python baseline.py
```

## Docker
```bash
docker build -t email-triage-env .
docker run -p 7860:7860 email-triage-env
```

## Baseline Scores
| Task | Score |
|------|-------|
| Easy | ~0.90 |
| Medium | ~0.75 |
| Hard | ~0.55 |