import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

from app.routes import health, merchants, trust, voice
from app.routes.auth import router as auth_router

app = FastAPI(
    title="Saarthi Trust Platform API",
    description="Mobile-first trust infrastructure backend for unbanked merchants in Nepal.",
    version="0.1.0"
)

if not os.path.exists("static"):
    os.makedirs("static")

# Mount the folder so the browser can play the .mp3 files
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. INCLUDE ROUTERS
app.include_router(health.router)
app.include_router(merchants.router, prefix="/api/merchants", tags=["merchants"])
app.include_router(trust.router, prefix="/api/trust", tags=["trust"])
app.include_router(voice.router, prefix="/api/voice", tags=["voice"])
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])

@app.get("/")
def read_root():
    return {
        "message": "Saarthi Trust Platform API is Running",
        "version": "0.1.0",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
