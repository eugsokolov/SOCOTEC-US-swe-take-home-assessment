#!/bin/sh
set -e

python seed.py
exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
