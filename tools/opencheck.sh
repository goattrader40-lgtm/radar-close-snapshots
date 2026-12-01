#!/bin/bash
# radar-tools "opencheck [YYYY-MM-DD] SYM ...": today's open from each source (Yahoo, Alpaca) -> radar-data probe_open.json
set -e
python3 radar/probe_open.py /tmp/probe_open.json "$@"
python3 radar/publish.py "open check" /tmp/probe_open.json
