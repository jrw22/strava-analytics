"""
Database operations for managing Strava activities.
"""
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy import desc
from .activity import Activity, get_session


class ActivityDatabase:
    """Manager for activity database operations."""

    def __init__(self, db_path: str):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.session = get_session(db_path)

    def get_latest_activity_date(self) -> Optional[datetime]:
        """
        Get the date of the most recent activity in the database.

        Returns:
            DateTime of latest activity or None if database is empty
        """
        latest = self.session.query(Activity).order_by(desc(Activity.start_date)).first()
        return latest.start_date if latest else None

    def activity_exists(self, activity_id: int) -> bool:
        """
        Check if an activity already exists in the database.

        Args:
            activity_id: Strava activity ID

        Returns:
            True if activity exists, False otherwise
        """
        return self.session.query(Activity).filter(Activity.id == activity_id).first() is not None

    def add_activity(self, activity_data: dict) -> Activity:
        """
        Add a new activity to the database.

        Args:
            activity_data: Activity dictionary from Strava API

        Returns:
            Created Activity object
        """
        activity = Activity.from_strava_dict(activity_data)
        self.session.add(activity)
        self.session.commit()
        return activity

    def update_activity(self, activity_data: dict) -> Activity:
        """
        Update an existing activity in the database.

        Args:
            activity_data: Activity dictionary from Strava API

        Returns:
            Updated Activity object
        """
        activity = self.session.query(Activity).filter(Activity.id == activity_data['id']).first()
        if activity:
            # Update fields from new data
            activity.name = activity_data.get('name')
            activity.type = activity_data.get('type')
            activity.sport_type = activity_data.get('sport_type')

            if activity_data.get('start_date'):
                activity.start_date = datetime.fromisoformat(activity_data['start_date'].replace('Z', '+00:00'))
            if activity_data.get('start_date_local'):
                activity.start_date_local = datetime.fromisoformat(activity_data['start_date_local'].replace('Z', '+00:00'))

            activity.timezone = activity_data.get('timezone')
            activity.distance = activity_data.get('distance')
            activity.moving_time = activity_data.get('moving_time')
            activity.elapsed_time = activity_data.get('elapsed_time')
            activity.average_speed = activity_data.get('average_speed')
            activity.max_speed = activity_data.get('max_speed')
            activity.total_elevation_gain = activity_data.get('total_elevation_gain')
            activity.elev_high = activity_data.get('elev_high')
            activity.elev_low = activity_data.get('elev_low')
            activity.average_heartrate = activity_data.get('average_heartrate')
            activity.max_heartrate = activity_data.get('max_heartrate')
            activity.average_watts = activity_data.get('average_watts')
            activity.max_watts = activity_data.get('max_watts')
            activity.average_cadence = activity_data.get('average_cadence')
            activity.kilojoules = activity_data.get('kilojoules')
            activity.calories = activity_data.get('calories')
            activity.achievement_count = activity_data.get('achievement_count')
            activity.kudos_count = activity_data.get('kudos_count')
            activity.comment_count = activity_data.get('comment_count')

            if activity_data.get('start_latlng'):
                activity.start_latlng = ','.join(map(str, activity_data['start_latlng']))
            if activity_data.get('end_latlng'):
                activity.end_latlng = ','.join(map(str, activity_data['end_latlng']))

            activity.raw_data = activity_data
            activity.updated_at = datetime.utcnow()

            self.session.commit()
        return activity

    def add_or_update_activity(self, activity_data: dict) -> Activity:
        """
        Add a new activity or update existing one.

        Args:
            activity_data: Activity dictionary from Strava API

        Returns:
            Activity object
        """
        if self.activity_exists(activity_data['id']):
            return self.update_activity(activity_data)
        else:
            return self.add_activity(activity_data)

    def bulk_add_or_update(self, activities_data: List[dict]) -> int:
        """
        Add or update multiple activities.

        Args:
            activities_data: List of activity dictionaries from Strava API

        Returns:
            Number of activities processed
        """
        count = 0
        for activity_data in activities_data:
            self.add_or_update_activity(activity_data)
            count += 1

        return count

    def get_all_activities(self) -> List[Dict]:
        """
        Get all activities from the database.

        Returns:
            List of activity dictionaries
        """
        activities = self.session.query(Activity).order_by(desc(Activity.start_date)).all()
        return [activity.to_dict() for activity in activities]

    def get_activities_since(self, since_date: datetime) -> List[Dict]:
        """
        Get activities since a specific date.

        Args:
            since_date: Only return activities after this date

        Returns:
            List of activity dictionaries
        """
        activities = (
            self.session.query(Activity)
            .filter(Activity.start_date >= since_date)
            .order_by(desc(Activity.start_date))
            .all()
        )
        return [activity.to_dict() for activity in activities]

    def get_activity_count(self) -> int:
        """Get total number of activities in database."""
        return self.session.query(Activity).count()

    def close(self):
        """Close database session."""
        self.session.close()
