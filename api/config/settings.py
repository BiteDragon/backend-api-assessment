# from pydantic_settings import BaseSettings

# class Settings(BaseSettings):
#     elasticsearch_url: str = "http://elasticsearch:9200"
#     redis_url: str = "redis://redis:6379"
#     elasticsearch_index: str = "users"       # Valid name 👍

#     class Config:
#         env_file = ".env"

# settings = Settings()

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    elasticsearch_url: str = "http://elasticsearch:9200"
    redis_url: str = "redis://redis:6379"
    elasticsearch_index: str = "users"

    class Config:
        env_file = ".env"
        env_prefix = ""  

settings = Settings()
