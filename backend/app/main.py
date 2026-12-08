from fastapi import FastAPI
from app.presentation.routers import chat, lessons, catalog

app = FastAPI(title="Schedule AI")

@app.get("/")
async def root():
    return {"status": "ok"}

app.include_router(lessons.router)
app.include_router(chat.router)
app.include_router(catalog.router)