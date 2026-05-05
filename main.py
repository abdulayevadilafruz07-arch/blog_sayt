from fastapi import FastAPI
from app1.router import router
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from redis import asyncio as aioredis

app = FastAPI(title="Asinxron Blog API")

@app.on_event("startup")
async def startup():
    # Redis ulanishi (host va portni o'zingiznikiga qarab sozlang)
    redis = aioredis.from_url("redis://localhost:6379", encoding="utf8", decode_responses=True)
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")

app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Blog saytiga xush kelibsiz!"}