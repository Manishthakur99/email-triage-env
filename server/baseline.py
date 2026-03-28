"""
Baseline inference script using Google Gemini (OpenAI-compatible).
Run: OPENAI_API_KEY=your_gemini_key python baseline.py
"""
import os
import json
import sys
from openai import OpenAI

sys.path.insert(0, os.path.dirname(__file__))
from email_environment import EmailEnvironment
from models import EmailAction

client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY", ""),
    base_url="https://api.groq.com/openai/v1",
)

SYSTEM_PROMPT = """You are an email triage assistant.
Given an email, respond with JSON only in this exact format:
{"label": "urgent|normal|spam", "priority": 1-5, "reply_draft": "your reply here"}
- label: urgent (needs immediate action), normal (routine), spam (junk/scam)
- priority: 1=highest urgency, 5=lowest
- reply_draft: a brief professional reply (empty string if spam)
Respond with JSON only. No explanation, no markdown, no extra text."""

def run_task(task_level: str) -> float:
    env = EmailEnvironment()
    obs = env.reset(task_level=task_level)

    print(f"\n  Email: '{obs.subject}' from {obs.sender}")

    prompt = f"""Subject: {obs.subject}
From: {obs.sender}
Body: {obs.body}

Triage this email and respond with JSON only."""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        data = json.loads(raw)

        action = EmailAction(
            label=data.get("label", "normal"),
            priority=int(data.get("priority", 3)),
            reply_draft=data.get("reply_draft", ""),
        )
        print(f"  Action: label={action.label}, priority={action.priority}")
        _, reward, _, _ = env.step(action)
        print(f"  Score: {reward:.3f}")
        return reward

    except Exception as e:
        print(f"  Error on {task_level}: {e}")
        return 0.0

if __name__ == "__main__":
    print("=" * 50)
    print("Running baseline inference on all 3 tasks...")
    print("=" * 50)

    scores = {}
    for level in ["easy", "medium", "hard"]:
        print(f"\nTask: {level.upper()}")
        score = run_task(level)
        scores[level] = score

    avg = sum(scores.values()) / len(scores)
    print("\n" + "=" * 50)
    print(f"easy:   {scores['easy']:.3f}")
    print(f"medium: {scores['medium']:.3f}")
    print(f"hard:   {scores['hard']:.3f}")
    print(f"avg:    {avg:.3f}")
    print("=" * 50)
    print(json.dumps(scores))
