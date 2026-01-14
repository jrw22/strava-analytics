"""
Analytics calculator for Strava activities.
Computes basic statistics and personal records.
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta, timezone
from collections import defaultdict


class StravaAnalytics:
    """Calculate analytics from Strava activities."""

    # Activity type mappings
    RUNNING_TYPES = ['Run', 'VirtualRun', 'TrailRun']
    CYCLING_TYPES = ['Ride', 'VirtualRide', 'GravelRide', 'MountainBikeRide']
    SWIMMING_TYPES = ['Swim']
    WEIGHTS_TYPES = ['WeightTraining', 'Workout']

    # Distance thresholds in meters
    RUNNING_DISTANCES = {
        '5k': 5000,
        '10k': 10000,
        'half_marathon': 21097.5,
        'marathon': 42195
    }

    def __init__(self, activities: List[Dict]):
        """
        Initialize analytics calculator.

        Args:
            activities: List of Strava activity dictionaries
        """
        self.activities = activities

    def get_activities_by_type(self, activity_types: List[str]) -> List[Dict]:
        """Filter activities by type."""
        return [
            activity for activity in self.activities
            if activity.get('type') in activity_types
        ]

    def calculate_basic_stats(self) -> Dict:
        """
        Calculate basic statistics for all activity types.

        Returns:
            Dictionary with stats for each activity type
        """
        stats = {
            'running': self._calculate_activity_stats(self.RUNNING_TYPES),
            'cycling': self._calculate_activity_stats(self.CYCLING_TYPES),
            'swimming': self._calculate_activity_stats(self.SWIMMING_TYPES),
            'weights': self._calculate_activity_stats(self.WEIGHTS_TYPES),
        }

        # Add overall summary
        stats['summary'] = {
            'total_activities': len(self.activities),
            'total_distance_km': sum(a.get('distance', 0) for a in self.activities) / 1000,
            'total_time_hours': sum(a.get('moving_time', 0) for a in self.activities) / 3600,
            'total_elevation_m': sum(a.get('total_elevation_gain', 0) for a in self.activities),
        }

        return stats

    def _calculate_activity_stats(self, activity_types: List[str]) -> Dict:
        """Calculate stats for a specific activity type."""
        activities = self.get_activities_by_type(activity_types)

        if not activities:
            return {
                'count': 0,
                'total_distance_km': 0,
                'total_time_hours': 0,
                'avg_distance_km': 0,
                'avg_pace_min_per_km': None,
                'avg_speed_kmh': 0,
                'total_elevation_m': 0,
            }

        total_distance = sum(a.get('distance', 0) for a in activities)
        total_time = sum(a.get('moving_time', 0) for a in activities)
        total_elevation = sum(a.get('total_elevation_gain', 0) for a in activities)

        avg_distance = total_distance / len(activities) if activities else 0
        avg_speed_kmh = (total_distance / 1000) / (total_time / 3600) if total_time > 0 else 0
        avg_pace = (total_time / 60) / (total_distance / 1000) if total_distance > 0 else None

        return {
            'count': len(activities),
            'total_distance_km': round(total_distance / 1000, 2),
            'total_time_hours': round(total_time / 3600, 2),
            'avg_distance_km': round(avg_distance / 1000, 2),
            'avg_pace_min_per_km': round(avg_pace, 2) if avg_pace else None,
            'avg_speed_kmh': round(avg_speed_kmh, 2),
            'total_elevation_m': round(total_elevation, 2),
        }

    def calculate_personal_records(self) -> Dict:
        """
        Calculate personal records.

        Returns:
            Dictionary with PRs for different categories
        """
        prs = {
            'running': self._calculate_running_prs(),
            'cycling': self._calculate_cycling_prs(),
        }

        return prs

    def _calculate_running_prs(self) -> Dict:
        """Calculate running personal records for standard distances."""
        running_activities = self.get_activities_by_type(self.RUNNING_TYPES)

        prs = {}

        for distance_name, distance_meters in self.RUNNING_DISTANCES.items():
            # Find activities close to this distance (within 5% tolerance)
            tolerance = distance_meters * 0.05
            candidates = [
                activity for activity in running_activities
                if abs(activity.get('distance', 0) - distance_meters) <= tolerance
            ]

            if not candidates:
                prs[distance_name] = None
                continue

            # Find fastest time
            best_activity = min(
                candidates,
                key=lambda x: x.get('moving_time', float('inf'))
            )

            moving_time = best_activity.get('moving_time', 0)
            distance = best_activity.get('distance', 0)
            pace = (moving_time / 60) / (distance / 1000) if distance > 0 else 0

            prs[distance_name] = {
                'time_seconds': moving_time,
                'time_formatted': self._format_time(moving_time),
                'pace_min_per_km': round(pace, 2),
                'pace_formatted': self._format_pace(pace),
                'date': best_activity.get('start_date_local'),
                'activity_id': best_activity.get('id'),
                'activity_name': best_activity.get('name'),
                'distance_km': round(distance / 1000, 2),
            }

        return prs

    def _calculate_cycling_prs(self) -> Dict:
        """Calculate cycling personal records (20 min power) from virtual cycling only."""
        # Only use virtual cycling for power PRs (more controlled/consistent environment)
        virtual_cycling_types = ['VirtualRide']
        virtual_cycling_activities = self.get_activities_by_type(virtual_cycling_types)

        # For 20 min power, we need activities that are at least 20 minutes long
        # and have average watts data
        candidates = [
            activity for activity in virtual_cycling_activities
            if activity.get('moving_time', 0) >= 1200  # 20 minutes
            and activity.get('average_watts') is not None
        ]

        if not candidates:
            return {
                '20_min_power': None
            }

        # Find highest average power for activities >= 20 minutes
        best_activity = max(
            candidates,
            key=lambda x: x.get('average_watts', 0)
        )

        return {
            '20_min_power': {
                'watts': best_activity.get('average_watts'),
                'date': best_activity.get('start_date_local'),
                'activity_id': best_activity.get('id'),
                'activity_name': best_activity.get('name'),
                'duration_minutes': round(best_activity.get('moving_time', 0) / 60, 2),
            }
        }

    def calculate_recent_activities(self, days: int = 7) -> List[Dict]:
        """
        Get recent activities with key metrics.

        Args:
            days: Number of days to look back

        Returns:
            List of recent activities with simplified data
        """
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

        recent = []
        for activity in self.activities:
            start_date_str = activity.get('start_date_local', activity.get('start_date'))
            if not start_date_str:
                continue

            start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))

            if start_date >= cutoff_date:
                distance = activity.get('distance', 0)
                moving_time = activity.get('moving_time', 0)
                pace = (moving_time / 60) / (distance / 1000) if distance > 0 else 0

                recent.append({
                    'id': activity.get('id'),
                    'name': activity.get('name'),
                    'type': activity.get('type'),
                    'date': start_date_str,
                    'distance_km': round(distance / 1000, 2),
                    'moving_time_formatted': self._format_time(moving_time),
                    'pace_min_per_km': round(pace, 2) if pace > 0 else None,
                    'average_speed_kmh': round(activity.get('average_speed', 0) * 3.6, 2),
                    'elevation_gain_m': round(activity.get('total_elevation_gain', 0), 2),
                    'average_heartrate': activity.get('average_heartrate'),
                    'average_watts': activity.get('average_watts'),
                })

        # Sort by date, most recent first
        recent.sort(key=lambda x: x['date'], reverse=True)

        return recent

    def _format_time(self, seconds: int) -> str:
        """Format seconds to HH:MM:SS."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"

    def _format_pace(self, pace_min_per_km: float) -> str:
        """
        Format pace in min/km to MM:SS format.

        Args:
            pace_min_per_km: Pace in minutes per kilometer

        Returns:
            Formatted string like "4:30" for 4:30 min/km
        """
        if pace_min_per_km <= 0:
            return "0:00"

        minutes = int(pace_min_per_km)
        seconds = int((pace_min_per_km - minutes) * 60)
        return f"{minutes}:{seconds:02d}"

    def _get_week_boundaries(self, reference_date: datetime) -> tuple:
        """
        Get the start and end of a week (Monday-Sunday) for a given date.

        Args:
            reference_date: The date to get the week for

        Returns:
            Tuple of (week_start, week_end) as timezone-aware datetimes
        """
        # Get the Monday of the week
        days_since_monday = reference_date.weekday()  # Monday is 0
        week_start = reference_date - timedelta(days=days_since_monday)
        # Set to start of day (00:00:00)
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

        # Get Sunday (end of week)
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)

        return week_start, week_end

    def calculate_weekly_totals(self) -> Dict:
        """
        Calculate training totals for current week and last week (Monday-Sunday).

        Returns:
            Dictionary with current_week and last_week totals
        """
        now = datetime.now(timezone.utc)

        # Current week boundaries
        current_week_start, current_week_end = self._get_week_boundaries(now)

        # Last week boundaries
        last_week_start = current_week_start - timedelta(days=7)
        last_week_end = current_week_start - timedelta(seconds=1)

        current_week_activities = []
        last_week_activities = []

        for activity in self.activities:
            start_date_str = activity.get('start_date_local', activity.get('start_date'))
            if not start_date_str:
                continue

            start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))

            if current_week_start <= start_date <= current_week_end:
                current_week_activities.append(activity)
            elif last_week_start <= start_date <= last_week_end:
                last_week_activities.append(activity)

        return {
            'current_week': self._calculate_week_summary(current_week_activities, current_week_start, current_week_end),
            'last_week': self._calculate_week_summary(last_week_activities, last_week_start, last_week_end),
        }

    def _calculate_week_summary(self, activities: List[Dict], week_start: datetime, week_end: datetime) -> Dict:
        """Calculate summary statistics for a week's activities."""
        if not activities:
            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'week_end': week_end.strftime('%Y-%m-%d'),
                'total_activities': 0,
                'total_distance_km': 0,
                'total_time_hours': 0,
                'total_time_formatted': '0:00',
                'total_elevation_m': 0,
                'by_type': {
                    'running': {'count': 0, 'distance_km': 0, 'time_hours': 0},
                    'cycling': {'count': 0, 'distance_km': 0, 'time_hours': 0},
                    'swimming': {'count': 0, 'distance_km': 0, 'time_hours': 0},
                    'weights': {'count': 0, 'distance_km': 0, 'time_hours': 0},
                }
            }

        total_distance = sum(a.get('distance', 0) for a in activities)
        total_time = sum(a.get('moving_time', 0) for a in activities)
        total_elevation = sum(a.get('total_elevation_gain', 0) for a in activities)

        # Calculate by type
        by_type = {
            'running': self._calculate_type_totals(activities, self.RUNNING_TYPES),
            'cycling': self._calculate_type_totals(activities, self.CYCLING_TYPES),
            'swimming': self._calculate_type_totals(activities, self.SWIMMING_TYPES),
            'weights': self._calculate_type_totals(activities, self.WEIGHTS_TYPES),
        }

        return {
            'week_start': week_start.strftime('%Y-%m-%d'),
            'week_end': week_end.strftime('%Y-%m-%d'),
            'total_activities': len(activities),
            'total_distance_km': round(total_distance / 1000, 2),
            'total_time_hours': round(total_time / 3600, 2),
            'total_time_formatted': self._format_time(total_time),
            'total_elevation_m': round(total_elevation, 2),
            'by_type': by_type,
        }

    def _calculate_type_totals(self, activities: List[Dict], activity_types: List[str]) -> Dict:
        """Calculate totals for a specific activity type."""
        type_activities = [a for a in activities if a.get('type') in activity_types]

        if not type_activities:
            return {
                'count': 0,
                'distance_km': 0,
                'time_hours': 0,
            }

        total_distance = sum(a.get('distance', 0) for a in type_activities)
        total_time = sum(a.get('moving_time', 0) for a in type_activities)

        return {
            'count': len(type_activities),
            'distance_km': round(total_distance / 1000, 2),
            'time_hours': round(total_time / 3600, 2),
        }

    def generate_analytics_report(self, recent_days: int = 7) -> Dict:
        """
        Generate a complete analytics report.

        Args:
            recent_days: Number of days for recent activities

        Returns:
            Complete analytics dictionary
        """
        return {
            'generated_at': datetime.now().isoformat(),
            'basic_stats': self.calculate_basic_stats(),
            'personal_records': self.calculate_personal_records(),
            'recent_activities': self.calculate_recent_activities(days=recent_days),
            'weekly_totals': self.calculate_weekly_totals(),
        }
