#!/bin/bash
# radar-tools "newskinds": how gaps on offerings, buybacks, settlements and investments held -> radar-data probe_newskinds.json (a study)
set -e
pip install --quiet numba numpy pandas
python3 scanner/fetch.py /tmp/bars.json.gz
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && git show origin/radar-data:stocks.json > /tmp/rd/stocks.json && git show origin/radar-data:themes.json > /tmp/rd/themes.json
python3 scanner/probe_newskinds.py --bars /tmp/bars.json.gz --stocks /tmp/rd/stocks.json --out /tmp/probe_newskinds.json --minutes 40
python3 radar/publish.py "news kinds study" /tmp/probe_newskinds.json
