import requests
from growwapi import GrowwAPI
import os
from dotenv import load_dotenv
import traceback
import json

load_dotenv("backend/.env")

# Monkeypatch requests.post
original_post = requests.post

def debug_post(url, **kwargs):
    print(f"\n[DEBUG] POST {url}")
    print(f"[DEBUG] Headers: {json.dumps(kwargs.get('headers', {}), indent=2)}")
    print(f"[DEBUG] Data: {json.dumps(kwargs.get('json', {}), indent=2)}")
    response = original_post(url, **kwargs)
    print(f"[DEBUG] Response Status: {response.status_code}")
    print(f"[DEBUG] Response Body: {response.text}")
    return response

requests.post = debug_post

api_key = os.getenv("GROWW_API_KEY")
api_secret = os.getenv("GROWW_API_SECRET")

print(f"API Key: {api_key[:10]}... (len={len(api_key) if api_key else 0})")
print(f"API Secret: {api_secret[:5]}... (len={len(api_secret) if api_secret else 0})")

try:
    print("Attempting to generate access token...")
    token = GrowwAPI.get_access_token(api_key=api_key, secret=api_secret)
    print(f"Generated Token: {token[:20]}... (len={len(token) if token else 0})")
    
    if token:
        print("Initializing GrowwAPI...")
        groww = GrowwAPI(token)
        print("Fetching balance...")
        balance = groww.get_available_margin_details()
        print(f"Balance: {balance}")
    else:
        print("Token generation returned None/Empty")

except Exception:
    traceback.print_exc()
