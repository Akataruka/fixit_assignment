from celery import Celery
from app.ai_inference import rewrite_with_tone
import os
import redis

CELERY_BROKER_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
celery_app = Celery("worker", broker=CELERY_BROKER_URL, backend=CELERY_BROKER_URL)
r = redis.Redis.from_url(CELERY_BROKER_URL)

@celery_app.task()
def rewrite_text_task(text: str, tone: str):
    cache_key = f"rewrite:{tone}:{text}"
    if r.exists(cache_key):
        return r.get(cache_key).decode()
    rewritten = rewrite_with_tone(text, tone)
    r.set(cache_key, rewritten, ex=3600)  # 1 hour TTL
    return rewritten
