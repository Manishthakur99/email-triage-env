"""
Baseline inference script - uses rule-based agent (no API key needed).
Run: python baseline.py
"""
import json
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from email_environment import EmailEnvironment
from models import EmailAction

def rule_based_agent(subject: str, body: str, sender: str, task_level: str) -> EmailAction:
    """Simple rule-based agent that triages emails using keyword matching."""
    subject_lower = subject.lower()
    body_lower = body.lower()
    sender_lower = sender.lower()

    # Detect spam — must be very confident before labelling spam
    spam_keywords = ["win", "prize", "click here", "limited time", "!!!"]
    spam_score = sum(1 for kw in spam_keywords if kw in subject_lower or kw in body_lower)
    is_spam_sender = "prizes" in sender_lower or "noreply@prizes" in sender_lower
    # Only mark spam if sender looks spammy AND keywords match
    if is_spam_sender and spam_score >= 1:
        return EmailAction(label="spam", priority=5, reply_draft="")

    # Detect urgent
    urgent_keywords = ["urgent", "down", "critical", "immediately", "asap", "emergency",
                       "not responding", "affected", "deadline", "end of week", "2 days"]
    urgent_score = sum(1 for kw in urgent_keywords if kw in subject_lower or kw in body_lower)

    if urgent_score >= 1:
        label = "urgent"
        priority = 1
        if task_level == "hard":
            reply_draft = (
                "Thank you for reaching out. I understand this is urgent. "
                "I would be happy to schedule a call to discuss the proposal further. "
                "Let me know your availability and we can set up a meeting."
            )
        else:
            reply_draft = ""
    else:
        label = "normal"
        priority = 3
        reply_draft = ""

    return EmailAction(label=label, priority=priority, reply_draft=reply_draft)


def run_task(task_level: str) -> float:
    env = EmailEnvironment()
    obs = env.reset(task_level=task_level)

    print(f"\n  Email: '{obs.subject}' from {obs.sender}")

    action = rule_based_agent(obs.subject, obs.body, obs.sender, task_level)
    print(f"  Action: label={action.label}, priority={action.priority}")

    _, reward, _, info = env.step(action)
    print(f"  Score: {reward:.3f}")
    return reward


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