import logging
from backend.services.groww_client import groww_client
from backend.services.risk_manager import risk_manager

logger = logging.getLogger(__name__)

class BotManager:
    def __init__(self):
        self.is_running = False
        self.current_status = "STOPPED"

    def start_trading(self):
        if not groww_client.is_authenticated:
            return {"status": "error", "message": "Not authenticated"}
        
        balance = groww_client.get_balance()
        if not risk_manager.check_account_balance(balance):
            return {"status": "error", "message": "Low balance"}

        self.is_running = True
        self.current_status = "RUNNING"
        logger.info("Trading started")
        return {"status": "success", "message": "Trading started"}

    def stop_trading(self):
        self.is_running = False
        self.current_status = "STOPPED"
        logger.info("Trading stopped")
        return {"status": "success", "message": "Trading stopped"}

    def get_status(self):
        return {
            "is_running": self.is_running,
            "status": self.current_status,
            "balance": groww_client.get_balance(),
            "is_authenticated": groww_client.is_authenticated
        }

bot_manager = BotManager()
