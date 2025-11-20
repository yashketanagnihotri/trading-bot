import logging
from growwapi import GrowwAPI
from backend.core.config import settings

logger = logging.getLogger(__name__)

class GrowwClient:
    def __init__(self):
        self.groww = None
        self.is_authenticated = False

    def login(self, access_token: str = None):
        """
        Login to Groww API using API Key and Secret to generate access token.
        """
        try:
            # If access_token is provided directly (e.g. from frontend), use it.
            if access_token:
                self.groww = GrowwAPI(access_token)
                self.is_authenticated = True
                logger.info("Successfully logged in with provided access token")
                return True

            # Otherwise, try to generate it from Key/Secret
            api_key = settings.GROWW_API_KEY
            api_secret = settings.GROWW_API_SECRET
            
            if not api_key or not api_secret:
                logger.error("API Key or Secret missing in settings")
                return False

            logger.info("Generating access token from API Key/Secret...")
            generated_token = GrowwAPI.get_access_token(api_key=api_key, secret=api_secret)
            
            if not generated_token:
                raise ValueError("Failed to generate access token")

            self.groww = GrowwAPI(generated_token)
            self.is_authenticated = True
            logger.info("Successfully logged in to Groww API")
            return True
        except Exception as e:
            logger.error(f"Failed to login to Groww API: {e}")
            return False

    def get_positions(self):
        """
        Fetch current positions.
        """
        if not self.is_authenticated:
            logger.warning("Not authenticated")
            return []
        try:
            return self.groww.get_positions_for_user()
        except Exception as e:
            logger.error(f"Error fetching positions: {e}")
            return []

    def place_order(self, order_details: dict):
        """
        Place an order.
        """
        if not self.is_authenticated:
            logger.warning("Not authenticated")
            return None
        try:
            return self.groww.place_order(order_details)
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None

    def get_balance(self):
        """
        Get account balance.
        """
        if not self.is_authenticated:
            return 0.0
        try:
            balance_data = self.groww.get_available_margin_details()
            logger.info(f"Balance Data: {balance_data}")
            # Extract clear cash (available balance)
            return balance_data.get('clear_cash', 0.0)
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return 0.0

groww_client = GrowwClient()
