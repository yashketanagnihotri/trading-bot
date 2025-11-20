from fastapi import APIRouter
from backend.services.bot_manager import bot_manager
from backend.services.groww_client import groww_client
from backend.services.news_monitor import news_monitor

router = APIRouter()

@router.post("/login")
async def login(access_token: str = None):
    success = groww_client.login(access_token)
    return {"success": success}

@router.get("/status")
async def get_status():
    return bot_manager.get_status()

@router.get("/positions")
async def get_positions():
    return groww_client.get_positions()

@router.post("/start")
async def start_trading():
    return await bot_manager.start_trading()

@router.post("/stop")
async def stop_trading():
    return await bot_manager.stop_trading()

@router.get("/news")
async def get_news():
    """Get latest news and market sentiment"""
    return news_monitor.get_news_summary()
