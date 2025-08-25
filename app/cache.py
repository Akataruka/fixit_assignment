import redis
import os

redis_url =  os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.Redis.from_url(redis_url) 

def get_cache(key):
    val = r.get(key)
    return val.decode() if val else None

def set_cache(key, value, ttl=3600):
    r.set(key, value, ex=ttl)
