from fastapi import FastAPI
from app1.router import router

app = FastAPI(title="Asinxron Blog API")

app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Blog saytiga xush kelibsiz!"}