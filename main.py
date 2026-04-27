from fastapi import FastAPI
from app1.router import router # router.py faylidan router obyektini olamiz

app = FastAPI(title="Asinxron Blog API")

# Barcha yo'llarni bitta router orqali ulaymiz
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Blog saytiga xush kelibsiz!"}