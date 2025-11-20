from fastapi import APIRouter, HTTPException, Body
from backend.services.groww_client import groww_client
from backend.services.bot_manager import bot_manager
from pydantic import BaseModel

router = APIRouter()

class LoginRequest(BaseModel):
    access_token: str

@router.post("/login")
async def login(request: LoginRequest):
    success = groww_client.login(request.access_token)
    if not success:
        raise HTTPException(status_code=401, detail="Login failed")
    return {"status": "success", "message": "Logged in"}

@router.get("/positions")
async def get_positions():
    return groww_client.get_positions()

@router.get("/status")
async def get_status():
    return bot_manager.get_status()

@router.post("/start")
async def start_trading():
    return bot_manager.start_trading()

@router.post("/stop")
async def stop_trading():
    return bot_manager.stop_trading()
