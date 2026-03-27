---
title: Email Triage OpenEnv
emoji: 📧
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
tags:
  - openenv
---

# Email Triage OpenEnv Environment

An OpenEnv environment where an AI agent learns to triage emails —
classifying urgency, setting priority, and drafting replies.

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

## Tasks
- **Easy**: Classify label only
- **Medium**: Classify + set priority
- **Hard**: Classify + prioritize + write reply

## Baseline Scores
| Task | Score |
|------|-------|
| Easy | 1.000 |
| Medium | 1.000 |
| Hard | 0.850 |
| Average | 0.950 |
