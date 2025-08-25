from fastapi import FastAPI, BackgroundTasks, HTTPException
from app.schemas import RewriteRequest, TaskStatus, RewriteResponse
from app.worker import celery_app, rewrite_text_task
import redis
import os

app = FastAPI()
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.Redis.from_url(redis_url)

@app.post("/rewrite/submit", response_model=TaskStatus)
def submit_rewrite(request: RewriteRequest):
    cache_key = f"rewrite:{request.tone}:{request.text}"
    if r.exists(cache_key):
        result = r.get(cache_key).decode()
        return TaskStatus(status="completed", task_id=None, result=result)
    task = rewrite_text_task.delay(request.text, request.tone)
    print(type(task))
    print(task)
    print(task.id)
    return TaskStatus(status="pending", task_id=task.id, result="")

@app.get("/rewrite/status/{task_id}", response_model=TaskStatus)
def get_status(task_id: str):
    task = celery_app.AsyncResult(task_id)
    if task.state == "SUCCESS":
        return TaskStatus(status="completed", task_id=task_id, result=task.result)
    elif task.state == "PENDING":
        return TaskStatus(status="pending", task_id=task_id, result=None)
    else:
        return TaskStatus(status="failed", task_id=task_id, result=str(task.info))
