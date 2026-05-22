#!/usr/bin/env bash
# Always run boss.py with the correct Python environment
set -e
cd "$(dirname "$0")"
exec /home/mohit/langgraph-env/bin/python boss.py "$@"
