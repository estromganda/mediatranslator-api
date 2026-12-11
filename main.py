from fastapi import FastAPI
from api.routes import translation

app = FastAPI()
app.include_router(translation.router, prefix="/api")

@app.get("/")
async def home():
    return {
        "message": "Media translator api",
    }
