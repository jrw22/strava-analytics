"""
Strava API client for fetching athlete activities.
"""
import os
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json


class StravaClient:
    """Client for interacting with Strava API v3."""

    BASE_URL = "https://www.strava.com/api/v3"

    def __init__(self, access_token: str):
        """
        Initialize Strava client with access token.

        Args:
            access_token: Valid Strava API access token
        """
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}"
        }

    def get_athlete(self) -> Dict:
        """Get the authenticated athlete's profile."""
        response = requests.get(
            f"{self.BASE_URL}/athlete",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()

    def get_activities(
        self,
        before: Optional[int] = None,
        after: Optional[int] = None,
        page: int = 1,
        per_page: int = 30
    ) -> List[Dict]:
        """
        Get athlete activities.

        Args:
            before: Unix timestamp to fetch activities before
            after: Unix timestamp to fetch activities after
            page: Page number
            per_page: Number of activities per page (max 200)

        Returns:
            List of activity dictionaries
        """
        params = {
            "page": page,
            "per_page": min(per_page, 200)
        }

        if before:
            params["before"] = before
        if after:
            params["after"] = after

        response = requests.get(
            f"{self.BASE_URL}/athlete/activities",
            headers=self.headers,
            params=params
        )
        response.raise_for_status()
        return response.json()

    def get_all_activities(
        self,
        after: Optional[datetime] = None,
        before: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Fetch all activities within a date range, handling pagination.

        Args:
            after: Fetch activities after this datetime
            before: Fetch activities before this datetime

        Returns:
            List of all activities
        """
        all_activities = []
        page = 1

        after_ts = int(after.timestamp()) if after else None
        before_ts = int(before.timestamp()) if before else None

        while True:
            activities = self.get_activities(
                before=before_ts,
                after=after_ts,
                page=page,
                per_page=200
            )

            if not activities:
                break

            all_activities.extend(activities)
            page += 1

            # Strava API returns empty list when no more activities
            if len(activities) < 200:
                break

        return all_activities

    def get_activity_detail(self, activity_id: int) -> Dict:
        """
        Get detailed information about a specific activity.

        Args:
            activity_id: The Strava activity ID

        Returns:
            Detailed activity dictionary
        """
        response = requests.get(
            f"{self.BASE_URL}/activities/{activity_id}",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()

    def get_activity_streams(
        self,
        activity_id: int,
        keys: List[str] = None
    ) -> Dict:
        """
        Get activity streams (time-series data).

        Args:
            activity_id: The Strava activity ID
            keys: List of stream types to fetch (e.g., 'time', 'distance', 'heartrate', 'watts')

        Returns:
            Dictionary of stream data
        """
        if keys is None:
            keys = ['time', 'distance', 'heartrate', 'watts', 'altitude', 'cadence']

        keys_str = ','.join(keys)

        response = requests.get(
            f"{self.BASE_URL}/activities/{activity_id}/streams",
            headers=self.headers,
            params={"keys": keys_str, "key_by_type": True}
        )
        response.raise_for_status()
        return response.json()


def create_client_from_env() -> StravaClient:
    """
    Create a Strava client from environment variables.
    Expects STRAVA_ACCESS_TOKEN to be set.

    Returns:
        Configured StravaClient
    """
    access_token = os.getenv("STRAVA_ACCESS_TOKEN")
    if not access_token:
        raise ValueError("STRAVA_ACCESS_TOKEN environment variable not set")

    return StravaClient(access_token)
