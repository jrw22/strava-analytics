#!/bin/bash
# Script to run the Strava analytics pipeline
# This script can be scheduled with cron

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the script directory
cd "$SCRIPT_DIR"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the pipeline
python3 pipeline.py "$@"

# Log the execution
echo "Pipeline executed at $(date)" >> logs/pipeline.log
