#!/bin/bash
# the retest's 1.25 / 1.5 ADR tests, 8 variants on 2 years (a study, Dec 5 2026) -> radar-data probe_retestadr.json
set -e
pip install --quiet numba numpy pandas
python3 scanner/fetch.py /tmp/bars.json.gz
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && git show origin/radar-data:stocks.json > /tmp/rd/stocks.json
RETEST_SINCE="${RETEST_SINCE:-}" python3 scanner/probe_retestadr.py --bars /tmp/bars.json.gz --stocks /tmp/rd/stocks.json --out /tmp/probe_retestadr.json
python3 radar/publish.py "retest ADR study" /tmp/probe_retestadr.json
