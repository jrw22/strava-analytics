#!/usr/bin/env python3
"""
Example script for displaying Strava analytics on a Raspberry Pi.

This demonstrates how to read and display the JSON data produced by the pipeline.
Adapt this for your specific display hardware (LCD, e-ink, etc.).
"""
import json
from pathlib import Path
from datetime import datetime


def load_summary(output_dir='output'):
    """Load the summary JSON file."""
    summary_path = Path(output_dir) / 'summary.json'

    if not summary_path.exists():
        print("No summary file found. Run the pipeline first.")
        return None

    with open(summary_path, 'r') as f:
        return json.load(f)


def load_recent_activities(output_dir='output'):
    """Load recent activities JSON file."""
    recent_path = Path(output_dir) / 'recent_activities.json'

    if not recent_path.exists():
        return []

    with open(recent_path, 'r') as f:
        return json.load(f)


def format_pr_display(prs):
    """Format personal records for display."""
    lines = []

    running = prs.get('running', {})
    if running.get('5k'):
        lines.append(f"5K:  {running['5k']}")
    if running.get('10k'):
        lines.append(f"10K: {running['10k']}")
    if running.get('half_marathon'):
        lines.append(f"HM:  {running['half_marathon']}")
    if running.get('marathon'):
        lines.append(f"MAR: {running['marathon']}")

    cycling = prs.get('cycling', {})
    if cycling.get('20_min_power'):
        lines.append(f"20min: {cycling['20_min_power']}")

    return lines


def display_on_terminal(summary, recent_activities):
    """
    Display analytics on terminal.
    Replace this with your display hardware code.
    """
    print("=" * 40)
    print("STRAVA ANALYTICS")
    print("=" * 40)
    print()

    # Last updated
    last_updated = datetime.fromisoformat(summary['last_updated'])
    print(f"Updated: {last_updated.strftime('%Y-%m-%d %H:%M')}")
    print()

    # Overview
    print("OVERVIEW")
    print("-" * 40)
    print(f"Total Activities: {summary['total_activities']}")
    print(f"Total Distance:   {summary['total_distance_km']:.1f} km")
    print()

    # Personal Records
    print("PERSONAL RECORDS")
    print("-" * 40)
    pr_lines = format_pr_display(summary['personal_records'])
    for line in pr_lines:
        print(line)
    print()

    # Last Activity
    if summary['last_activity']:
        activity = summary['last_activity']
        print("LAST ACTIVITY")
        print("-" * 40)
        print(f"Type:     {activity['type']}")
        print(f"Distance: {activity['distance_km']} km")
        print(f"Time:     {activity['moving_time_formatted']}")
        if activity.get('pace_min_per_km'):
            print(f"Pace:     {activity['pace_min_per_km']:.2f} min/km")
        print()

    # Recent Activities
    if recent_activities:
        print("RECENT ACTIVITIES")
        print("-" * 40)
        for activity in recent_activities[:5]:
            date = datetime.fromisoformat(activity['date'].replace('Z', '+00:00'))
            print(f"{date.strftime('%m/%d')} | {activity['type'][:4]} | "
                  f"{activity['distance_km']:5.1f}km | {activity['moving_time_formatted']}")

    print("=" * 40)


def display_on_lcd():
    """
    Example for LCD displays (like 16x2 or 20x4).
    Requires appropriate library for your hardware.
    """
    summary = load_summary()
    if not summary:
        return

    # Example for 20x4 LCD:
    # Line 1: Title
    # Line 2: Activities & Distance
    # Line 3: Best 5K time
    # Line 4: Last activity info

    line1 = "STRAVA STATS"
    line2 = f"Acts:{summary['total_activities']} Km:{summary['total_distance_km']:.0f}"
    line3 = f"5K PR: {summary['personal_records']['running']['5k']}"

    if summary['last_activity']:
        last = summary['last_activity']
        line4 = f"{last['type'][:6]} {last['distance_km']:.1f}km"
    else:
        line4 = ""

    # Send to LCD (pseudo-code):
    # lcd.clear()
    # lcd.write_line(0, line1)
    # lcd.write_line(1, line2)
    # lcd.write_line(2, line3)
    # lcd.write_line(3, line4)

    print("LCD Display Lines:")
    print(f"1: {line1}")
    print(f"2: {line2}")
    print(f"3: {line3}")
    print(f"4: {line4}")


def display_on_epaper():
    """
    Example for e-paper displays (like Waveshare e-ink).
    Requires appropriate library for your hardware.
    """
    summary = load_summary()
    if not summary:
        return

    # Pseudo-code for e-paper:
    # from PIL import Image, ImageDraw, ImageFont
    #
    # image = Image.new('1', (250, 122), 255)  # 250x122 pixels, white background
    # draw = ImageDraw.Draw(image)
    # font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    #
    # # Draw text
    # draw.text((10, 10), "STRAVA STATS", font=font, fill=0)
    # draw.text((10, 30), f"Activities: {summary['total_activities']}", font=font, fill=0)
    # draw.text((10, 50), f"5K PR: {summary['personal_records']['running']['5k']}", font=font, fill=0)
    #
    # # Display on e-paper
    # epd.display(epd.getbuffer(image))

    print("E-paper display would show:")
    print(f"Activities: {summary['total_activities']}")
    print(f"Distance: {summary['total_distance_km']:.1f} km")
    print(f"5K PR: {summary['personal_records']['running']['5k']}")


def main():
    """Main function - displays analytics."""
    output_dir = 'output'  # Change this if your files are elsewhere

    # Load data
    summary = load_summary(output_dir)
    if not summary:
        print("ERROR: Could not load summary data")
        return

    recent_activities = load_recent_activities(output_dir)

    # Display on terminal (replace with your display function)
    display_on_terminal(summary, recent_activities)

    # Uncomment for your specific display:
    # display_on_lcd()
    # display_on_epaper()


if __name__ == '__main__':
    main()
