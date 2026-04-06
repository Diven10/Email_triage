from fastapi import FastAPI
from pydantic import BaseModel
from models import Action
from environment import CodeReviewEnv

app = FastAPI(title="CodeGuard OpenEnv")
env = CodeReviewEnv()

class ResetRequest(BaseModel):
    task_level: str = "easy"

@app.post("/reset")
def reset(req: ResetRequest):
    obs = env.reset(req.task_level)
    return {"observation": obs}

@app.post("/step")
def step(action: Action):
    obs, reward, done, info = env.step(action)
    return {
        "observation": obs,
        "reward": reward,
        "done": done,
        "info": info
    }

@app.get("/state")
def state():
    return env.state()