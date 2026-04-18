#!/usr/bin/env python3
"""
Export Garmin activity data using the existing garminconnect library.
"""

import sys
import os
import argparse
import json
import csv
from datetime import datetime, timedelta

# Add the garmin-health-analysis scripts directory to the path
SKILL_SCRIPTS_DIR = '/home/sgoh/.openclaw/workspace/skills/garmin-health-analysis/scripts'
sys.path.insert(0, SKILL_SCRIPTS_DIR)

from garmin_auth import get_client
from garmin_data import fetch_activities

__version__ = "1.0.0"


def format_table(activities):
    """Format activities as a simple table."""
    if not activities:
        return "No activities found."

    # Define columns
    columns = [
        ("Date", lambda a: a.get("date", "")),
        ("Type", lambda a: a.get("activity_type", "")),
        ("Name", lambda a: a.get("activity_name", "")),
        ("Duration (min)", lambda a: round(a.get("duration_seconds", 0) / 60, 1) if a.get("duration_seconds") else ""),
        ("Distance (km)", lambda a: round(a.get("distance_meters", 0) / 1000, 2) if a.get("distance_meters") else ""),
        ("Calories", lambda a: a.get("calories", "")),
        ("Avg HR", lambda a: a.get("avg_hr", "")),
        ("Max HR", lambda a: a.get("max_hr", "")),
    ]

    # Header
    header = " | ".join(col[0] for col in columns)
    separator = "-+-".join(["-" * len(col[0]) for col in columns])

    # Rows
    rows = []
    for act in activities:
        row = " | ".join(str(col[1](act)) for col in columns)
        rows.append(row)

    return "\n".join([header, separator] + rows)


def format_csv(activities):
    """Format activities as CSV."""
    if not activities:
        return "date,activity_type,activity_name,duration_seconds,distance_meters,calories,avg_hr,max_hr"

    output = []
    writer = csv.DictWriter(output, fieldnames=[
        "date", "activity_type", "activity_name", "duration_seconds",
        "distance_meters", "calories", "avg_hr", "max_hr"
    ])
    writer.writeheader()
    for act in activities:
        writer.writerow(act)
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description="Export Garmin activity data")
    parser.add_argument("--days", type=int, default=7, help="Number of days to look back (default: 7)")
    parser.add_argument("--format", choices=["json", "csv", "table"], default="table", help="Output format (default: table)")
    parser.add_argument("--output", type=str, help="Output file path (if not provided, prints to stdout)")
    parser.add_argument("--version", action="store_true", help="Print version and exit")

    args = parser.parse_args()

    if args.version:
        print(f"garmin-export version {__version__}")
        return

    # Get authenticated client
    client = get_client()
    if not client:
        error_msg = {
            "error": "Not authenticated. Please run:",
            "command": "python3 /home/sgoh/.openclaw/workspace/skills/garmin-health-analysis/scripts/garmin_auth.py login --email YOUR_EMAIL --password YOUR_PASSWORD"
        }
        if args.format == "json":
            result = json.dumps(error_msg, indent=2)
        elif args.format == "csv":
            result = "error\nNot authenticated. Please run the login command."
        else:  # table
            result = "Error: Not authenticated. Please run the login command."

        if args.output:
            with open(args.output, 'w') as f:
                f.write(result)
        else:
            print(result)
        return

    # Fetch activities
    try:
        result = fetch_activities(client, days=args.days)
        if "error" in result:
            if args.format == "json":
                output = json.dumps(result, indent=2)
            elif args.format == "csv":
                output = f"error\n{result['error']}"
            else:
                output = f"Error: {result['error']}"
        else:
            activities = result.get("activities", [])
            if args.format == "json":
                output = json.dumps({
                    "activities": activities,
                    "count": len(activities),
                    "period": f"{result.get('start')} to {result.get('end')}"
                }, indent=2)
            elif args.format == "csv":
                output = format_csv(activities)
            else:  # table
                output = format_table(activities)
    except Exception as e:
        error_msg = {"error": str(e)}
        if args.format == "json":
            output = json.dumps(error_msg, indent=2)
        elif args.format == "csv":
            output = f"error\n{str(e)}"
        else:
            output = f"Error: {str(e)}"

    # Output
    if args.output:
        with open(args.output, 'w') as f:
            f.write(output)
    else:
        print(output)


if __name__ == "__main__":
    main()