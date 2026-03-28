import random
from uuid import uuid4
from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State
from models import EmailAction, EmailObservation

EMAILS = {
    "easy": [
        {
            "subject": "URGENT: Server is down!",
            "body": "Production database is not responding. All customers affected.",
            "sender": "ops@company.com",
            "correct_label": "urgent",
            "correct_priority": 1,
        },
        {
            "subject": "Win a free iPhone!!!",
            "body": "Click here to claim your prize now! Limited time offer!",
            "sender": "noreply@prizes123.com",
            "correct_label": "spam",
            "correct_priority": 5,
        },
        {
            "subject": "Team lunch on Friday",
            "body": "Hey team, lunch at 1pm Friday at the usual place.",
            "sender": "manager@company.com",
            "correct_label": "normal",
            "correct_priority": 3,
        },
        {
            "subject": "CRITICAL: Payment system failure",
            "body": "All transactions are failing. Revenue impact every minute.",
            "sender": "alerts@payments.com",
            "correct_label": "urgent",
            "correct_priority": 1,
        },
        {
            "subject": "You have won $1,000,000!!!",
            "body": "Congratulations! Send your bank details to claim your reward.",
            "sender": "winner@lottery-scam.com",
            "correct_label": "spam",
            "correct_priority": 5,
        },
        {
            "subject": "Office closed on Monday",
            "body": "Just a reminder that the office will be closed on Monday for the holiday.",
            "sender": "hr@company.com",
            "correct_label": "normal",
            "correct_priority": 4,
        },
        {
            "subject": "Security breach detected",
            "body": "Unauthorized access detected on admin account. Immediate action required.",
            "sender": "security@company.com",
            "correct_label": "urgent",
            "correct_priority": 1,
        },
        {
            "subject": "Free Viagra pills cheap!!!",
            "body": "Buy now get 90% discount. No prescription needed. Click here.",
            "sender": "deals@pharma-spam.net",
            "correct_label": "spam",
            "correct_priority": 5,
        },
        {
            "subject": "Monthly newsletter",
            "body": "Here is our monthly company update with news and announcements.",
            "sender": "newsletter@company.com",
            "correct_label": "normal",
            "correct_priority": 4,
        },
        {
            "subject": "ALERT: Disk space 99% full",
            "body": "Production server disk is almost full. Services may crash soon.",
            "sender": "monitoring@infra.com",
            "correct_label": "urgent",
            "correct_priority": 1,
        },
    ],
    "medium": [
        {
            "subject": "Follow-up on Q3 report",
            "body": "Hi, wanted to check if the Q3 financial report is ready. Board meeting is in 2 days.",
            "sender": "cfo@company.com",
            "correct_label": "urgent",
            "correct_priority": 2,
        },
        {
            "subject": "Your subscription is expiring",
            "body": "Your annual subscription expires in 7 days. Renew to avoid interruption.",
            "sender": "billing@service.com",
            "correct_label": "normal",
            "correct_priority": 3,
        },
        {
            "subject": "Interview scheduled for tomorrow",
            "body": "Your interview for Senior Engineer role is confirmed for 10am tomorrow.",
            "sender": "hr@bigtech.com",
            "correct_label": "urgent",
            "correct_priority": 2,
        },
        {
            "subject": "Feedback on your presentation",
            "body": "Great job on the presentation last week. A few minor suggestions when you have time.",
            "sender": "director@company.com",
            "correct_label": "normal",
            "correct_priority": 3,
        },
        {
            "subject": "Client escalation - unhappy customer",
            "body": "Client ABC Corp is threatening to cancel their $500k contract. Need response today.",
            "sender": "sales@company.com",
            "correct_label": "urgent",
            "correct_priority": 1,
        },
        {
            "subject": "New office supplies catalog",
            "body": "Browse our latest catalog for office supply discounts this quarter.",
            "sender": "supplies@vendor.com",
            "correct_label": "normal",
            "correct_priority": 5,
        },
        {
            "subject": "Legal: Contract needs signature by Friday",
            "body": "The vendor contract expires Friday. Please review and sign before deadline.",
            "sender": "legal@company.com",
            "correct_label": "urgent",
            "correct_priority": 2,
        },
        {
            "subject": "Team building event next month",
            "body": "We are planning a team outing next month. Please fill out the preference form.",
            "sender": "events@company.com",
            "correct_label": "normal",
            "correct_priority": 4,
        },
    ],
    "hard": [
        {
            "subject": "Regarding our partnership proposal",
            "body": "Following our call last week, I would like to discuss the terms further. We have a competing offer from another vendor and need a decision by end of week.",
            "sender": "partner@bigcorp.com",
            "correct_label": "urgent",
            "correct_priority": 2,
            "expected_reply_keywords": ["discuss", "proposal", "meeting", "schedule", "decision"],
        },
        {
            "subject": "Investor update request",
            "body": "Our board meets next Tuesday and would like an update on Q4 projections and current runway. Please send the deck by Monday EOD.",
            "sender": "investor@vc-firm.com",
            "correct_label": "urgent",
            "correct_priority": 1,
            "expected_reply_keywords": ["deck", "Monday", "projections", "send", "update"],
        },
        {
            "subject": "Product feedback from enterprise client",
            "body": "We have been using your platform for 3 months. Overall positive but we have 3 specific feature requests that would determine our renewal decision next quarter.",
            "sender": "cto@enterprise-client.com",
            "correct_label": "urgent",
            "correct_priority": 2,
            "expected_reply_keywords": ["features", "renewal", "call", "discuss", "feedback"],
        },
        {
            "subject": "Press inquiry about recent outage",
            "body": "I am a reporter at TechCrunch covering your service outage last week. I need an official comment by 5pm today for my article.",
            "sender": "reporter@techcrunch.com",
            "correct_label": "urgent",
            "correct_priority": 1,
            "expected_reply_keywords": ["comment", "statement", "outage", "response", "contact"],
        },
        {
            "subject": "Resignation letter",
            "body": "After much consideration I have decided to resign from my position effective two weeks from today. I appreciate the opportunities provided and will ensure a smooth handover.",
            "sender": "seniorengineer@company.com",
            "correct_label": "urgent",
            "correct_priority": 2,
            "expected_reply_keywords": ["appreciate", "transition", "handover", "discuss", "meeting"],
        },
    ],
}

class EmailEnvironment(Environment):
    SUPPORTS_CONCURRENT_SESSIONS = True

    def __init__(self):
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self._task_level = "easy"
        self._current_email = None
        self._episode_score = 0.0
        self._max_steps = 3

    def reset(self, task_level: str = "easy") -> EmailObservation:
        self._task_level = task_level if task_level in EMAILS else "easy"
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self._episode_score = 0.0
        self._current_email = random.choice(EMAILS[self._task_level])
        return EmailObservation(
            subject=self._current_email["subject"],
            body=self._current_email["body"],
            sender=self._current_email["sender"],
            task_level=self._task_level,
            step=0,
            score=0.0,
        )

    def step(self, action: EmailAction):
        email = self._current_email
        score = self._grade_action(action, email)
        self._episode_score = score
        self._state.step_count += 1
        done = self._state.step_count >= self._max_steps
        obs = EmailObservation(
            subject=email["subject"],
            body=email["body"],
            sender=email["sender"],
            task_level=self._task_level,
            step=self._state.step_count,
            score=score,
        )
        return obs, score, done, {"episode_score": score}

    def state(self) -> State:
        return self._state

    def _grade_action(self, action: EmailAction, email: dict) -> float:
        score = 0.0

        # Label scoring (0.5 weight)
        if action.label == email["correct_label"]:
            score += 0.5
        elif self._is_close_label(action.label, email["correct_label"]):
            score += 0.2

        # Priority scoring (0.3 weight)
        correct_p = email.get("correct_priority", 3)
        diff = abs(action.priority - correct_p)
        if diff == 0:
            score += 0.3
        elif diff == 1:
            score += 0.15

        # Reply scoring for hard tasks (0.2 weight)
        if self._task_level == "hard":
            keywords = email.get("expected_reply_keywords", [])
            if keywords and action.reply_draft:
                reply_lower = action.reply_draft.lower()
                hits = sum(1 for kw in keywords if kw in reply_lower)
                score += 0.2 * (hits / len(keywords))
        else:
            if action.label == email["correct_label"]:
                score += 0.2

        return round(min(score, 1.0), 3)

    def _is_close_label(self, predicted: str, correct: str) -> bool:
        close = {"urgent": ["normal"], "normal": ["urgent"]}
        return predicted in close.get(correct, [])
