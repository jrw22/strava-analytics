# Quick Start Guide

Get your Strava analytics pipeline up and running in 5 minutes.

## 1. Install Dependencies

```bash
python3 -m venv venv
  venv/bin/activate
pip install -r requirements.txt
```

## 2. Get Strava API Credentials

1. Go to https://www.strava.com/settings/api
2. Create an application (use any name, set Authorization Callback Domain to `localhost`)
3. Copy your **Client ID** and **Client Secret**

## 3. Configure

```bash
cp .env.example .env
```

Edit `.env` and add your Client ID and Client Secret:
```
STRAVA_CLIENT_ID=12345
STRAVA_CLIENT_SECRET=abc123def456...
```

## 4. Get Access Token

Run the helper script:
```bash
./get_token.py
```

This will:
1. Give you a URL to visit
2. Ask you to paste the authorization code
3. Automatically update your `.env` file with the access token

## 5. Run the Pipeline

```bash
./pipeline.py
```

You should see:
```
==================================================
Strava Analytics Pipeline
==================================================
Connected as: Your Name
Fetching activities from last 90 days...
Fetched 42 activities
Calculating analytics...
✓ Saved complete report to output/analytics.json
✓ Saved basic stats to output/stats.json
✓ Saved personal records to output/personal_records.json
✓ Saved recent activities to output/recent_activities.json
✓ Saved display summary to output/summary.json
==================================================
Pipeline completed successfully!
==================================================
```

## 6. Check Your Output

```bash
cat output/summary.json
```

## 7. Schedule with Cron (Optional)

```bash
mkdir -p logs
crontab -e
```

Add this line to run daily at 6 AM:
```
0 6 * * * /Users/jackwalker/strava-analytics/run_pipeline.sh
```

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Customize analytics in [src/analytics/calculator.py](src/analytics/calculator.py)
- Set up Raspberry Pi to read the JSON files

## Troubleshooting

**"STRAVA_ACCESS_TOKEN not found"**
- Make sure you ran `./get_token.py` and it updated your `.env` file

**"Failed to connect to Strava"**
- Your access token may have expired (they last 6 hours)
- Run `./get_token.py` again to get a fresh token

**"No activities found"**
- Check that you have activities in the last 90 days
- Try increasing `--days-back`: `./pipeline.py --days-back 365`

## Quick Reference

```bash
# Run with default settings (90 days back, 7 days recent)
./pipeline.py

# Fetch more historical data
./pipeline.py --days-back 180

# Show more recent activities
./pipeline.py --recent-days 14

# Custom output directory
./pipeline.py --output-dir /path/to/output

# Get help
./pipeline.py --help
```
