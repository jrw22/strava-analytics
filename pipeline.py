#!/usr/bin/env python3
"""
Strava Analytics Pipeline

Fetches activities from Strava API and generates analytics JSON files
for consumption by Raspberry Pi display.
"""
import os
import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from api import create_client_from_env
from analytics import StravaAnalytics
from models import ActivityDatabase


def setup_environment():
    """Load environment variables."""
    load_dotenv()

    # Verify required environment variables
    if not os.getenv('STRAVA_ACCESS_TOKEN'):
        print("ERROR: STRAVA_ACCESS_TOKEN not found in environment")
        print("Please set it in your .env file or environment")
        sys.exit(1)


def sync_activities(client, db: ActivityDatabase, force_full_sync: bool = False):
    """
    Sync activities from Strava to local database.
    Only fetches new activities unless force_full_sync is True.

    Args:
        client: StravaClient instance
        db: ActivityDatabase instance
        force_full_sync: If True, fetch all activities from Strava

    Returns:
        Number of new/updated activities
    """
    if force_full_sync:
        print("Performing full sync - fetching all activities from Strava...")
        activities = client.get_all_activities()
        print(f"Fetched {len(activities)} activities from Strava")
    else:
        # Check for latest activity in database
        latest_date = db.get_latest_activity_date()

        if latest_date:
            print(f"Latest activity in database: {latest_date.strftime('%Y-%m-%d %H:%M')}")
            print("Fetching only new activities since last sync...")
            activities = client.get_all_activities(after=latest_date)
            print(f"Fetched {len(activities)} new activities from Strava")
        else:
            print("Database is empty - performing initial sync...")
            print("Fetching all activities from Strava (this may take a while)...")
            activities = client.get_all_activities()
            print(f"Fetched {len(activities)} activities from Strava")

    if not activities:
        print("No new activities to sync")
        return 0

    # Add/update activities in database
    print("Syncing activities to database...")
    count = db.bulk_add_or_update(activities)
    print(f"✓ Synced {count} activities to database")

    return count


def generate_analytics(activities, recent_days: int = 7):
    """
    Generate analytics from activities.

    Args:
        activities: List of activity dictionaries
        recent_days: Number of days for recent activities section

    Returns:
        Analytics dictionary
    """
    print("Calculating analytics...")

    analytics = StravaAnalytics(activities)
    report = analytics.generate_analytics_report(recent_days=recent_days)

    return report


def save_json_output(data: dict, output_dir: str = 'output'):
    """
    Save analytics data to JSON files.

    Args:
        data: Analytics dictionary
        output_dir: Output directory path
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Save complete report
    full_report_path = output_path / 'analytics.json'
    with open(full_report_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"✓ Saved complete report to {full_report_path}")

    # Save individual files for easier consumption
    stats_path = output_path / 'stats.json'
    with open(stats_path, 'w') as f:
        json.dump(data['basic_stats'], f, indent=2)
    print(f"✓ Saved basic stats to {stats_path}")

    prs_path = output_path / 'personal_records.json'
    with open(prs_path, 'w') as f:
        json.dump(data['personal_records'], f, indent=2)
    print(f"✓ Saved personal records to {prs_path}")

    recent_path = output_path / 'recent_activities.json'
    with open(recent_path, 'w') as f:
        json.dump(data['recent_activities'], f, indent=2)
    print(f"✓ Saved recent activities to {recent_path}")

    # Save weekly totals
    weekly_path = output_path / 'weekly_totals.json'
    with open(weekly_path, 'w') as f:
        json.dump(data['weekly_totals'], f, indent=2)
    print(f"✓ Saved weekly totals to {weekly_path}")

    # Save a summary file optimized for small displays
    summary = {
        'last_updated': data['generated_at'],
        'total_activities': data['basic_stats']['summary']['total_activities'],
        'total_distance_km': data['basic_stats']['summary']['total_distance_km'],
        'personal_records': {
            'running': {
                k: v['time_formatted'] if v else None
                for k, v in data['personal_records']['running'].items()
            },
            'cycling': {
                '20_min_power': (
                    f"{data['personal_records']['cycling']['20_min_power']['watts']}W"
                    if data['personal_records']['cycling']['20_min_power']
                    else None
                )
            }
        },
        'last_activity': data['recent_activities'][0] if data['recent_activities'] else None,
        'weekly_totals': data['weekly_totals'],
    }

    summary_path = output_path / 'summary.json'
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"✓ Saved display summary to {summary_path}")


def main():
    """Main pipeline execution."""
    parser = argparse.ArgumentParser(
        description='Strava Analytics Pipeline'
    )
    parser.add_argument(
        '--full-sync',
        action='store_true',
        help='Fetch all activities from Strava (ignores database cache)'
    )
    parser.add_argument(
        '--recent-days',
        type=int,
        default=7,
        help='Number of days for recent activities section (default: 7)'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='output',
        help='Output directory for JSON files (default: output)'
    )
    parser.add_argument(
        '--db-path',
        type=str,
        default=None,
        help='Path to SQLite database (default: from .env DATABASE_PATH)'
    )

    args = parser.parse_args()

    print("=" * 50)
    print("Strava Analytics Pipeline")
    print("=" * 50)

    # Setup
    setup_environment()

    # Get database path
    db_path = args.db_path or os.getenv('DATABASE_PATH', 'data/strava.db')
    print(f"Using database: {db_path}")

    # Ensure data directory exists
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    # Initialize database
    try:
        db = ActivityDatabase(db_path)
        activity_count = db.get_activity_count()
        print(f"Database contains {activity_count} activities")
    except Exception as e:
        print(f"ERROR: Failed to initialize database: {e}")
        sys.exit(1)

    # Create Strava client
    try:
        client = create_client_from_env()
        athlete = client.get_athlete()
        print(f"Connected as: {athlete['firstname']} {athlete['lastname']}")
    except Exception as e:
        print(f"ERROR: Failed to connect to Strava: {e}")
        db.close()
        sys.exit(1)

    # Sync activities from Strava to database
    try:
        new_count = sync_activities(client, db, force_full_sync=args.full_sync)
        if new_count > 0:
            print(f"Database now contains {db.get_activity_count()} activities")
    except Exception as e:
        print(f"ERROR: Failed to sync activities: {e}")
        db.close()
        sys.exit(1)

    # Get all activities from database for analytics
    try:
        print("Loading activities from database...")
        activities = db.get_all_activities()
        print(f"Loaded {len(activities)} activities")
    except Exception as e:
        print(f"ERROR: Failed to load activities from database: {e}")
        db.close()
        sys.exit(1)

    if not activities:
        print("No activities found. Exiting.")
        db.close()
        sys.exit(0)

    # Generate analytics
    try:
        analytics_data = generate_analytics(activities, recent_days=args.recent_days)
    except Exception as e:
        print(f"ERROR: Failed to generate analytics: {e}")
        db.close()
        sys.exit(1)

    # Save output
    try:
        save_json_output(analytics_data, output_dir=args.output_dir)
    except Exception as e:
        print(f"ERROR: Failed to save output: {e}")
        db.close()
        sys.exit(1)

    # Close database
    db.close()

    print("=" * 50)
    print("Pipeline completed successfully!")
    print("=" * 50)


if __name__ == '__main__':
    main()
