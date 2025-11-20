import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.core.config import settings
import logging

logger = logging.getLogger(__name__)

class RiskManager:
    def __init__(self):
        self.min_balance_threshold = 1000.0 # Example threshold

    def check_account_balance(self, current_balance: float):
        """
        Checks if the account balance is below the threshold.
        Sends an email if it is.
        """
        if current_balance < self.min_balance_threshold:
            logger.warning(f"Low balance detected: {current_balance}")
            self.send_low_balance_email(current_balance)
            return False # Trading should be paused
        return True

    def send_low_balance_email(self, balance: float):
        """
        Sends an email alert for low balance.
        """
        if not settings.EMAIL_SENDER or not settings.EMAIL_PASSWORD or not settings.EMAIL_RECEIVER:
            logger.warning("Email credentials not set. Skipping alert.")
            return

        try:
            msg = MIMEMultipart()
            msg['From'] = settings.EMAIL_SENDER
            msg['To'] = settings.EMAIL_RECEIVER
            msg['Subject'] = "CRITICAL: Low Account Balance - Trading Paused"

            body = f"Your account balance is low: ₹{balance}. Trading has been paused. Please add funds to resume."
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(settings.EMAIL_SENDER, settings.EMAIL_PASSWORD)
            text = msg.as_string()
            server.sendmail(settings.EMAIL_SENDER, settings.EMAIL_RECEIVER, text)
            server.quit()
            logger.info("Low balance email sent successfully.")
        except Exception as e:
            logger.error(f"Failed to send email: {e}")

    def validate_order(self, order_type: str, symbol: str, current_positions: list):
        """
        Validates the order against risk rules.
        1. Option Buying Only (No naked selling).
        2. Sell Only Owned Positions.
        """
        # Rule 1: Option Buying Only (for opening positions)
        # If it's a SELL order, it must be closing an existing position.
        if order_type == "SELL":
            # Check if we have the position
            position = next((p for p in current_positions if p['symbol'] == symbol), None)
            if not position or position['quantity'] <= 0:
                logger.warning(f"Rejected SELL order for {symbol}: No existing position to sell.")
                return False
        
        # If it's a BUY order, we assume it's buying an option (Call/Put).
        # We could add checks here to ensure it's not a Future if strictly Option Buying.
        
        return True

risk_manager = RiskManager()
