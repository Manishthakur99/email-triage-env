import os
import subprocess
from fastapi import FastAPI
from openenv.core.env_server import HTTPEnvServer
from email_environment import EmailEnvironment
from models import EmailAction, EmailObservation

# Create the env server
server = HTTPEnvServer(
    env=EmailEnvironment,
    action_cls=EmailAction,
    observation_cls=EmailObservation,
    max_concurrent_envs=4,
)

app = FastAPI(title="Email Triage OpenEnv", version="1.0.0")
server.register_routes(app)

# --- Required extra endpoints ---

@app.get("/tasks")
def get_tasks():
    return [
        {
            "id": "easy",
            "name": "Label only",
            "description": "Classify one email as urgent, normal, or spam.",
            "difficulty": "easy",
            "action_schema": EmailAction.model_json_schema(),
        },
        {
            "id": "medium",
            "name": "Label and priority",
            "description": "Classify the email AND set a priority 1-5.",
            "difficulty": "medium",
            "action_schema": EmailAction.model_json_schema(),
        },
        {
            "id": "hard",
            "name": "Full triage with reply",
            "description": "Label, prioritize, AND draft a reply email.",
            "difficulty": "hard",
            "action_schema": EmailAction.model_json_schema(),
        },
    ]

@app.post("/grader")
def grade_episode(session_id: str, score: float):
    return {"session_id": session_id, "grader_score": round(score, 3)}

@app.post("/baseline")
def run_baseline():
    """Trigger baseline.py and return scores."""
    try:
        result = subprocess.run(
            ["python", "baseline.py"],
            capture_output=True, text=True, timeout=120
        )
        return {"status": "ok", "output": result.stdout, "errors": result.stderr}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    
    def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()