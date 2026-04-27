#!/bin/bash

# Baymax CLI Launcher
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Run CLI
python baymax_cli.py
