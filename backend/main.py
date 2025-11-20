from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = FastAPI(title="Groww FnO Trading Bot", version="1.0.0")

# CORS Configuration
origins = [
    "http://localhost:3000",  # Next.js frontend
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from backend.api.routes import router
from backend.services.groww_client import groww_client
from backend.core.config import settings

app.include_router(router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    print("Attempting auto-login with API Key/Secret...")
    if groww_client.login():
        print("Auto-login successful")
    else:
        print("Auto-login failed")

@app.get("/")
async def root():
    return {"message": "Groww FnO Trading Bot API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
