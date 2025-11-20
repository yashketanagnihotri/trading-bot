from growwapi import GrowwAPI
import os
from dotenv import load_dotenv
import json

load_dotenv("backend/.env")

api_key = os.getenv("GROWW_API_KEY")
secret = os.getenv("GROWW_API_SECRET")

print(f"API Key: {api_key[:20]}...")
print(f"Secret: {secret[:10]}...")

try:
    print("\nGenerating access token...")
    access_token = GrowwAPI.get_access_token(api_key=api_key, secret=secret)
    print(f"Token: {access_token[:20]}...")
    
    print("\nInitializing GrowwAPI...")
    groww = GrowwAPI(access_token)
    
    print("\nFetching margin details...")
    margin_data = groww.get_available_margin_details()
    print(f"\nMargin Data:\n{json.dumps(margin_data, indent=2)}")
    
    print("\nFetching holdings...")
    holdings = groww.get_holdings_for_user(timeout=5)
    print(f"\nHoldings:\n{json.dumps(holdings, indent=2)}")
    
except Exception as e:
    import traceback
    traceback.print_exc()
