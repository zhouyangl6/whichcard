#!/bin/sh
# Re-run the WhichCard checks (needs node with jsdom, and python3).
# Usage: sh tests/run.sh
set -e
cd "$(dirname "$0")/.."
node tests/drive.js index.html cards.json > /tmp/whichcard-run.json
python3 tests/oracle.py /tmp/whichcard-run.json
node tests/benefits.js index.html cards.json
