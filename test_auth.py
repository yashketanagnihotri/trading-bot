from growwapi import GrowwAPI
import os
from dotenv import load_dotenv

load_dotenv("backend/.env")

token = os.getenv("GROWW_ACCESS_TOKEN")
print(f"Testing with token: {token[:20]}...")

try:
    groww = GrowwAPI(token)
    print("GrowwAPI initialized.")
    
    print("Fetching balance...")
    balance = groww.get_available_margin_details()
    print(f"Balance Data: {balance}")
    
    print("Fetching positions...")
    positions = groww.get_positions_for_user()
    print(f"Positions: {positions}")

except Exception as e:
    print(f"Error: {e}")
