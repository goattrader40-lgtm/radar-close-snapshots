#!/bin/bash
# radar-tools "newstext": every gap-up's own headlines and summaries, kept -> radar-data probe_newstext.json.gz (a study, test branch only)
set -e
pip install --quiet numba numpy pandas
python3 scanner/fetch.py /tmp/bars.json.gz
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && git show origin/radar-data:stocks.json > /tmp/rd/stocks.json
python3 scanner/probe_newstext.py --bars /tmp/bars.json.gz --stocks /tmp/rd/stocks.json --out /tmp/probe_newstext.json.gz --minutes 40
python3 radar/publish.py "news text study" /tmp/probe_newstext.json.gz
