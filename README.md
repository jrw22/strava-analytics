# Strava Analytics Pipeline

A Python pipeline that extracts data from the Strava API about your running, cycling, swimming, and weight training activities and produces analytics for consumption by a Raspberry Pi display.

## Features

- Fetches activities from Strava API
- Calculates basic statistics for running, cycling, swimming, and weight training
- Tracks personal records:
  - Running: 5K, 10K, Half Marathon, Marathon
  - Cycling: 20-minute power
- Generates JSON output files optimized for small displays
- Scheduled execution via cron

## Setup

### 1. Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Get Strava API Credentials

1. Go to https://www.strava.com/settings/api
2. Create an application
3. Note your Client ID and Client Secret

### 3. Get Your Access Token

You need to get a Strava access token. There are two ways:

#### Option A: Manual OAuth Flow (Recommended)

1. Replace `YOUR_CLIENT_ID` below and visit this URL:
```
https://www.strava.com/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri=http://localhost&response_type=code&scope=activity:read_all
```

2. Authorize the application. You'll be redirected to `http://localhost/?code=AUTHORIZATION_CODE`

3. Copy the `code` from the URL and exchange it for an access token:
```bash
curl -X POST https://www.strava.com/oauth/token \
  -d client_id=YOUR_CLIENT_ID \
  -d client_secret=YOUR_CLIENT_SECRET \
  -d code=AUTHORIZATION_CODE \
  -d grant_type=authorization_code
```

4. The response will include an `access_token` - save this!

#### Option B: Use stravalib (if you prefer Python)

```python
from stravalib.client import Client

client = Client()
authorize_url = client.authorization_url(
    client_id=YOUR_CLIENT_ID,
    redirect_uri='http://localhost',
    scope=['activity:read_all']
)
print(authorize_url)
# Visit URL, get code, then:
token_response = client.exchange_code_for_token(
    client_id=YOUR_CLIENT_ID,
    client_secret=YOUR_CLIENT_SECRET,
    code=AUTHORIZATION_CODE
)
print(token_response['access_token'])
```

### 4. Configure Environment Variables

Copy the example environment file and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` and set:
```
STRAVA_ACCESS_TOKEN=your_access_token_here
```

## Usage

### Run Manually

```bash
# Activate virtual environment
source venv/bin/activate

# Run the pipeline (incremental sync - only fetches new activities)
./pipeline.py

# First run will fetch ALL historical activities and store them in SQLite database
# Subsequent runs only fetch new activities since last sync (much faster!)

# Or with custom options
./pipeline.py --recent-days 14 --output-dir output

# Force full sync (re-fetch all activities from Strava)
./pipeline.py --full-sync
```

### How Incremental Sync Works

The pipeline now uses a local SQLite database to store all your activities:

1. **First run**: Fetches ALL activities from Strava and stores them in `data/strava.db`
2. **Subsequent runs**: Only fetches activities newer than the latest one in the database
3. **Analytics**: Generated from the complete local database, not just recent activities

This means:
- ✓ Much faster subsequent runs (only fetches new data)
- ✓ Access to complete activity history for analytics
- ✓ Personal records calculated from all-time data
- ✓ Reduced API calls to Strava

### Schedule with Cron

Create a logs directory:
```bash
mkdir -p logs
```

Edit your crontab:
```bash
crontab -e
```

Add a line to run the pipeline (examples):

```bash
# Run every day at 6 AM
0 6 * * * /Users/jackwalker/strava-analytics/run_pipeline.sh

# Run every 6 hours
0 */6 * * * /Users/jackwalker/strava-analytics/run_pipeline.sh

# Run every Monday at 8 AM
0 8 * * 1 /Users/jackwalker/strava-analytics/run_pipeline.sh
```

**Important**: Use absolute paths in cron jobs!

## Output Files

The pipeline generates several JSON files in the `output/` directory:

### `analytics.json`
Complete analytics report with all data.

### `stats.json`
Basic statistics by activity type:
```json
{
  "running": {
    "count": 42,
    "total_distance_km": 250.5,
    "avg_pace_min_per_km": 5.2,
    ...
  },
  "cycling": { ... },
  "swimming": { ... },
  "weights": { ... }
}
```

### `personal_records.json`
Personal records for different distances and efforts:
```json
{
  "running": {
    "5k": {
      "time_formatted": "22:30",
      "pace_min_per_km": 4.5,
      "date": "2025-12-15",
      ...
    },
    "marathon": { ... }
  },
  "cycling": {
    "20_min_power": {
      "watts": 285,
      "date": "2025-11-20",
      ...
    }
  }
}
```

### `recent_activities.json`
List of recent activities with key metrics.

### `summary.json`
Compact summary optimized for small displays:
```json
{
  "last_updated": "2026-01-14T19:45:00",
  "total_activities": 156,
  "total_distance_km": 1250.5,
  "personal_records": {
    "running": {
      "5k": "22:30",
      "10k": "47:15",
      "half_marathon": "1:45:30",
      "marathon": "3:42:15"
    },
    "cycling": {
      "20_min_power": "285W"
    }
  },
  "last_activity": { ... }
}
```

## Raspberry Pi Integration

### Transfer Files

You can transfer the JSON files to your Raspberry Pi using:

```bash
# One-time setup
rsync -avz output/ pi@raspberrypi.local:/home/pi/strava-data/

# Or add to run_pipeline.sh for automatic sync
```

### Reading on Raspberry Pi

Your Raspberry Pi display script can simply read the JSON files:

```python
import json

# Read the summary for display
with open('/home/pi/strava-data/summary.json', 'r') as f:
    data = json.load(f)

print(f"Total Activities: {data['total_activities']}")
print(f"5K PR: {data['personal_records']['running']['5k']}")
```

## Troubleshooting

### Access Token Expires

Strava access tokens expire. If you get authentication errors:
1. Refresh your token using the OAuth flow
2. Update `STRAVA_ACCESS_TOKEN` in `.env`

### No Activities Found

- Check your `--days-back` parameter
- Verify your access token has `activity:read_all` scope

### Missing Personal Records

- PRs require activities close to standard distances (within 5% tolerance)
- For cycling power, activities must be at least 20 minutes long

## Development

### Project Structure

```
strava-analytics/
├── src/
│   ├── api/              # Strava API client
│   ├── analytics/        # Analytics calculation engine
│   ├── auth/             # (Future: OAuth flow helpers)
│   └── models/           # (Future: Data models)
├── output/               # Generated JSON files
├── data/                 # (Future: Local database)
├── logs/                 # Pipeline execution logs
├── pipeline.py           # Main pipeline script
├── run_pipeline.sh       # Shell wrapper for cron
└── requirements.txt      # Python dependencies
```

### Extending Analytics

Add custom analytics by extending the `StravaAnalytics` class in [src/analytics/calculator.py](src/analytics/calculator.py).

## License

MIT
