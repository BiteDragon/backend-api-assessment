from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import status, users
from api.config.elasticsearch import init_elasticsearch
from api.config.redis_client import init_redis

app = FastAPI(
    title="Backend Assignment API",
    version="1.0.0",
    description="Backend assignment using FastAPI, Elasticsearch & Redis.",
    docs_url="/docs",            # Default docs UI
    redoc_url="/redoc",          # Alternative documentation
    openapi_url="/openapi.json", # Schema URL
    root_path="/api"                 # Root base path for the API
)

# this is just optional as we are directly testing with swaager UI we edo not nned it but if we need test on postman or Frontend it requires
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # Can restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import time
from fastapi import FastAPI
from elasticsearch import Elasticsearch

def wait_for_elasticsearch(url: str, timeout: int = 120):
    start = time.time()
    while time.time() - start < timeout:
        try:
            es = Elasticsearch(url)
            if es.ping():
                print("🎯 Elasticsearch is ready!")
                return es
            else:
                print("⏳ Waiting for Elasticsearch...")
        except Exception:
            print("⏳ Elasticsearch is not ready yet...")
        time.sleep(5)
    raise Exception("🔥 Elasticsearch not ready after waiting!")


@app.on_event("startup")
async def startup_event():
    es_client = wait_for_elasticsearch("http://elasticsearch:9200")
    init_elasticsearch()  
    init_redis()          

# This is our Default Home endpoint
@app.get("/", tags=["Health Check"])
async def home():
    return {
        "message": "Welcome to Backend Assignment API",
        "docs": "/api/docs",
        "status_endpoint": "/status"
    }

# This is our Routers
app.include_router(status.router, prefix="/status", tags=["Status"])
app.include_router(users.router, prefix="/users", tags=["Users"])
