#!/usr/bin/env python3
"""
Helper script to obtain Strava access token via OAuth flow.
"""
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv('STRAVA_CLIENT_ID')
CLIENT_SECRET = os.getenv('STRAVA_CLIENT_SECRET')

if not CLIENT_ID or not CLIENT_SECRET:
    print("ERROR: Please set STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET in .env file")
    exit(1)

print("=" * 70)
print("Strava Access Token Helper")
print("=" * 70)
print()
print("Step 1: Visit this URL to authorize the application:")
print()
authorize_url = f"https://www.strava.com/oauth/authorize?client_id={CLIENT_ID}&redirect_uri=http://localhost&response_type=code&scope=activity:read_all"
print(authorize_url)
print()
print("Step 2: After authorizing, you'll be redirected to a URL like:")
print("  http://localhost/?state=&code=AUTHORIZATION_CODE&scope=read,activity:read_all")
print()
print("Step 3: Copy the 'code' parameter from that URL and paste it here:")
code = input("Authorization code: ").strip()

if not code:
    print("No code provided. Exiting.")
    exit(1)

print()
print("Exchanging code for access token...")

import requests

response = requests.post(
    'https://www.strava.com/oauth/token',
    data={
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code'
    }
)

if response.status_code != 200:
    print(f"ERROR: Failed to get access token: {response.text}")
    exit(1)

token_data = response.json()

print()
print("=" * 70)
print("SUCCESS! Here's your access token:")
print("=" * 70)
print()
print(f"Access Token: {token_data['access_token']}")
print(f"Refresh Token: {token_data['refresh_token']}")
print(f"Expires At: {token_data['expires_at']}")
print()
print("Add this line to your .env file:")
print(f"STRAVA_ACCESS_TOKEN={token_data['access_token']}")
print()
print("=" * 70)

# Optionally update .env file
print()
update = input("Would you like to automatically update your .env file? (y/n): ").strip().lower()

if update == 'y':
    env_path = '.env'

    # Read existing .env or create new
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()

        # Replace or add access token
        found = False
        for i, line in enumerate(lines):
            if line.startswith('STRAVA_ACCESS_TOKEN='):
                lines[i] = f"STRAVA_ACCESS_TOKEN={token_data['access_token']}\n"
                found = True
                break

        if not found:
            lines.append(f"\nSTRAVA_ACCESS_TOKEN={token_data['access_token']}\n")

        with open(env_path, 'w') as f:
            f.writelines(lines)
    else:
        with open(env_path, 'w') as f:
            f.write(f"STRAVA_CLIENT_ID={CLIENT_ID}\n")
            f.write(f"STRAVA_CLIENT_SECRET={CLIENT_SECRET}\n")
            f.write(f"STRAVA_ACCESS_TOKEN={token_data['access_token']}\n")

    print(f"✓ Updated {env_path}")
    print()
    print("You're all set! Run ./pipeline.py to test it.")
