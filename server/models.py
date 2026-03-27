from pydantic import Field
from openenv.core.env_server.types import Action, Observation

class EmailAction(Action):
    """Action the agent takes on an email."""
    label: str = Field(..., description="Email category: 'urgent', 'normal', or 'spam'")
    priority: int = Field(default=3, description="Priority 1 (highest) to 5 (lowest)")
    reply_draft: str = Field(default="", description="Optional reply text for the email")

class EmailObservation(Observation):
    """What the agent sees — one email to triage."""
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body text")
    sender: str = Field(..., description="Sender email address")
    task_level: str = Field(..., description="Task difficulty: easy, medium, or hard")
    step: int = Field(default=0, description="Current step in episode")
    score: float = Field(default=0.0, description="Running score so far")