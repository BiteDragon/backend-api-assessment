import redis
import json
from api.config.settings import settings

redis_client = None

def get_redis_client():
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return redis_client

def init_redis():
    client = get_redis_client()
    client.ping()
    print("Redis connection established")


#This Function is used to cache the user and only availaible for upto 1 hour
def cache_user(email: str, user_data: dict, ttl: int = 3600):
    client = get_redis_client()
    client.setex(f"user:{email}", ttl, json.dumps(user_data))


#This function is used to get the user from the cache
def get_cached_user(email: str):
    client = get_redis_client()
    cached = client.get(f"user:{email}")
    return json.loads(cached) if cached else None