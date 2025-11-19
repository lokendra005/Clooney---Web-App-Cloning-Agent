#!/bin/bash

# Run Clooney Agent

set -e

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the agent
python agent/orchestrator.py "$@"


