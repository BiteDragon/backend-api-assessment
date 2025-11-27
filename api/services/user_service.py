from api.config.elasticsearch import get_es_client
from api.config.redis_client import cache_user, get_cached_user
from api.config.settings import settings
from api.models.user import UserCreate

def create_user(user: UserCreate):
    es = get_es_client()
    
    user_data = {
        "name": user.name,
        "email": user.email,
        "role": user.role
    }
    
    es.index(index=settings.elasticsearch_index, id=user.email, document=user_data)
    
    cache_user(user.email, user_data)
    
    return user_data

def get_user_by_email(email: str):
    cached = get_cached_user(email)
    if cached:
        return cached
    
    es = get_es_client()
    
    try:
        result = es.get(index=settings.elasticsearch_index, id=email)
        user_data = result['_source']
        cache_user(email, user_data)
        return user_data
    except Exception:
        return None