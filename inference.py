

import json

def inference(observation: dict) -> dict:
    """
    observation keys: subject, body, sender, task_level
    action keys: label, priority, reply_draft (optional)
    """
    subject = observation.get("subject", "").lower()
    body = observation.get("body", "").lower()
    task_level = observation.get("task_level", "easy")

    # --- Label classification ---
    spam_keywords = ["unsubscribe", "click here", "free offer", "lottery", "winner"]
    urgent_keywords = ["urgent", "asap", "immediately", "critical", "emergency", "deadline"]

    label = "normal"
    if any(kw in subject or kw in body for kw in spam_keywords):
        label = "spam"
    elif any(kw in subject or kw in body for kw in urgent_keywords):
        label = "urgent"

    # --- Priority ---
    priority = 3  # default
    if label == "urgent":
        priority = 1
    elif label == "spam":
        priority = 5

    action = {"label": label, "priority": priority}

    # --- Reply draft (only for hard tasks) ---
    if task_level == "hard":
        sender = observation.get("sender", "there")
        action["reply_draft"] = (
            f"Hi,\n\nThank you for your email regarding '{observation.get('subject', '')}'. "
            f"We have received your message and will get back to you shortly.\n\nBest regards"
        )

    return action