import random
from uuid import uuid4
from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State
from models import EmailAction, EmailObservation

# Sample emails for each task level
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
    ],
    "medium": [
        {
            "subject": "Follow-up on Q3 report",
            "body": "Hi, wanted to check if the Q3 financial report is ready. The board meeting is in 2 days and we need it for the presentation.",
            "sender": "cfo@company.com",
            "correct_label": "urgent",
            "correct_priority": 2,
        },
        {
            "subject": "Your subscription is expiring",
            "body": "Your annual subscription expires in 7 days. Renew now to avoid service interruption.",
            "sender": "billing@service.com",
            "correct_label": "normal",
            "correct_priority": 3,
        },
    ],
    "hard": [
        {
            "subject": "Regarding our partnership proposal",
            "body": "Following our call last week, I'd like to discuss the terms further. We have a competing offer from another vendor and need a decision by end of week. Looking forward to your thoughts.",
            "sender": "partner@bigcorp.com",
            "correct_label": "urgent",
            "correct_priority": 2,
            "expected_reply_keywords": ["discuss", "proposal", "meeting", "schedule", "call"],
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
            score += 0.2  # partial credit

        # Priority scoring (0.3 weight)
        correct_p = email.get("correct_priority", 3)
        diff = abs(action.priority - correct_p)
        if diff == 0:
            score += 0.3
        elif diff == 1:
            score += 0.15
        # diff >= 2 gets no priority score

        # Reply scoring for hard tasks (0.2 weight)
        if self._task_level == "hard":
            keywords = email.get("expected_reply_keywords", [])
            if keywords and action.reply_draft:
                reply_lower = action.reply_draft.lower()
                hits = sum(1 for kw in keywords if kw in reply_lower)
                score += 0.2 * (hits / len(keywords))
        else:
            # For easy/medium, give full 0.2 if label was correct
            if action.label == email["correct_label"]:
                score += 0.2

        return round(min(score, 1.0), 3)

    def _is_close_label(self, predicted: str, correct: str) -> bool:
        close = {"urgent": ["normal"], "normal": ["urgent"]}
        return predicted in close.get(correct, [])