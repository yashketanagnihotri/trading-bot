import logging
import time
import asyncio
from backend.services.groww_client import groww_client
from backend.services.risk_manager import risk_manager
from backend.services.news_monitor import news_monitor
from backend.core.config import settings

logger = logging.getLogger(__name__)

class BotManager:
    def __init__(self):
        self.is_running = False
        self.current_status = "STOPPED"
        self.last_api_call = 0
        self.last_news_check = 0
        self.trading_loop_task = None

    async def start_trading(self):
        if self.is_running:
            return {"status": "error", "message": "Already running"}
        
        # Check if authenticated
        if not groww_client.is_authenticated:
            return {"status": "error", "message": "Not authenticated with Groww"}
        
        # Check minimum balance requirement
        balance = groww_client.get_balance()
        min_balance = 1000  # Minimum ₹1000 required
        
        if balance < min_balance:
            logger.warning(f"Insufficient balance: ₹{balance}. Minimum required: ₹{min_balance}")
            return {
                "status": "error", 
                "message": f"Insufficient balance. Current: ₹{balance:.2f}, Required: ₹{min_balance}"
            }
        
        self.is_running = True
        self.current_status = "RUNNING"
        logger.info(f"Trading bot started with balance: ₹{balance}")
        
        # Start the trading loop
        self.trading_loop_task = asyncio.create_task(self._trading_loop())
        
        return {"status": "success", "message": "Trading started", "balance": balance}

    async def stop_trading(self):
        self.is_running = False
        self.current_status = "STOPPED"
        
        if self.trading_loop_task:
            self.trading_loop_task.cancel()
            try:
                await self.trading_loop_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Trading bot stopped")
        return {"message": "Trading stopped"}
    
    async def _trading_loop(self):
        """Main trading loop - runs every 1 second"""
        logger.info("Trading loop started with 1-second interval")
        
        while self.is_running:
            try:
                # Check news events (every 5 minutes)
                if settings.ENABLE_NEWS_MONITORING:
                    if time.time() - self.last_news_check > settings.NEWS_CHECK_INTERVAL:
                        if news_monitor.should_pause_trading():
                            logger.warning("Trading paused due to news event")
                            self.current_status = "PAUSED_NEWS"
                            await asyncio.sleep(settings.BOT_LOOP_INTERVAL)
                            continue
                        self.last_news_check = time.time()
                
                # Rate-limited operations (every 5 seconds)
                if time.time() - self.last_api_call >= settings.API_RATE_LIMIT:
                    # Check balance and risk
                    balance = groww_client.get_balance()
                    if not risk_manager.check_balance_threshold(balance):
                        logger.warning("Low balance detected, pausing trading")
                        self.current_status = "PAUSED_LOW_BALANCE"
                        await asyncio.sleep(settings.BOT_LOOP_INTERVAL)
                        continue
                    
                    # TODO: Fetch market data and generate signals
                    # This will be implemented in strategy_engine
                    
                    self.last_api_call = time.time()
                    self.current_status = "RUNNING"
                
                # Sleep for 1 second before next iteration
                await asyncio.sleep(settings.BOT_LOOP_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in trading loop: {e}")
                await asyncio.sleep(settings.BOT_LOOP_INTERVAL)

    def get_status(self):
        return {
            "is_running": self.is_running,
            "status": self.current_status,
            "balance": groww_client.get_balance(),
            "is_authenticated": groww_client.is_authenticated
        }

bot_manager = BotManager()
