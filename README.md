# Garmin Export CLI

A CLI tool to export Garmin activity data using the existing `gog` CLI and garminconnect library.

## Installation

The tool is designed to be run from a temporary directory. No installation is required.

## Usage

```bash
python3 garmin_export.py [options]
```

### Options

- `--days INT` - Number of days to look back (default: 7)
- `--format FORMAT` - Output format: json, csv, or table (default: table)
- `--output FILE` - Output file path (if not provided, prints to stdout)

### Examples

**Get activities from the last 7 days as a formatted table (default):**
```bash
python3 garmin_export.py
```

**Get activities from the last 30 days as JSON:**
```bash
python3 garmin_export.py --days 30 --format json
```

**Get activities from the last 14 days as CSV and save to file:**
```bash
python3 garmin_export.py --days 14 --format csv --output garmin_activities.csv
```

**Get activities from the last 3 days and save as JSON:**
```bash
python3 garmin_export.py --days 3 --format json --output activities.json
```

## Output Formats

### Table Format (default)
```
Date        | Type       | Name              | Duration (min) | Distance (km) | Calories | Avg HR | Max HR
------------|------------|-------------------|----------------|---------------|----------|--------|--------
2026-04-12  | running    | Morning Run       | 45.2           | 5.8           | 320      | 142    | 168
2026-04-10  | cycling    | Weekend Ride      | 120.5          | 32.1          | 850      | 135    | 152
```

### JSON Format
```json
{
  "activities": [
    {
      "date": "2026-04-12",
      "activity_type": "running",
      "activity_name": "Morning Run",
      "duration_seconds": 2712,
      "distance_meters": 5800,
      "calories": 320,
      "avg_hr": 142,
      "max_hr": 168
    }
  ],
  "count": 1,
  "period": "2026-04-06 to 2026-04-12"
}
```

### CSV Format
```
date,activity_type,activity_name,duration_seconds,distance_meters,calories,avg_hr,max_hr
2026-04-12,running,Morning Run,2712,5800,320,142,168
2026-04-10,cycling,Weekend Ride,7230,32100,850,135,152
```

## Authentication

Before using this tool, you need to authenticate with Garmin Connect. Run:

```bash
python3 /home/sgoh/.openclaw/workspace/skills/garmin-health-analysis/scripts/garmin_auth.py login --email YOUR_GARMIN_EMAIL --password YOUR_GARMIN_PASSWORD
```

Authentication tokens are stored in `~/.clawdbot/garmin/`.

## Notes

- This tool uses the garminconnect library directly, not the `gog` CLI (as Garmin support is not available in the standard gog distribution)
- If no activities are found for the specified period, appropriate messages will be displayed
- Errors (such as authentication issues) will be reported in the selected output format