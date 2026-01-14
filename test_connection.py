#!/usr/bin/env python3
"""
Test script to verify Strava API connection.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from api import create_client_from_env

def main():
    print("Testing Strava API connection...")
    print()

    # Load environment
    load_dotenv()

    if not os.getenv('STRAVA_ACCESS_TOKEN'):
        print("❌ ERROR: STRAVA_ACCESS_TOKEN not found in environment")
        print("Run ./get_token.py to get your access token")
        sys.exit(1)

    try:
        client = create_client_from_env()
        athlete = client.get_athlete()

        print("✓ Successfully connected to Strava API!")
        print()
        print(f"Athlete: {athlete['firstname']} {athlete['lastname']}")
        print(f"Username: {athlete['username']}")
        print(f"City: {athlete.get('city', 'N/A')}, {athlete.get('country', 'N/A')}")
        print()

        # Test fetching activities
        print("Fetching recent activities...")
        activities = client.get_activities(per_page=5)
        print(f"✓ Found {len(activities)} recent activities")
        print()

        if activities:
            print("Most recent activities:")
            for i, activity in enumerate(activities[:3], 1):
                activity_type = activity.get('type', 'Unknown')
                name = activity.get('name', 'Unnamed')
                distance_km = activity.get('distance', 0) / 1000
                date = activity.get('start_date_local', '')
                print(f"  {i}. {name} ({activity_type}) - {distance_km:.2f}km on {date[:10]}")

        print()
        print("✓ All tests passed! You're ready to run the pipeline.")
        print("Run: ./pipeline.py")

    except Exception as e:
        print(f"❌ ERROR: {e}")
        print()
        print("Troubleshooting:")
        print("1. Make sure your access token is valid")
        print("2. Run ./get_token.py to get a fresh token")
        print("3. Check that your token has 'activity:read_all' scope")
        sys.exit(1)

if __name__ == '__main__':
    main()
