#!/bin/bash
# radar-tools "newsraw HUT INFQ": what the news code sees for a few stocks (filings, exhibits, headlines) -> radar-data probe_news.json
set -e
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && git show origin/radar-data:stocks.json > /tmp/rd/stocks.json
python3 radar/probe_news.py /tmp/rd/stocks.json /tmp/probe_news.json "$@"
python3 radar/publish.py "news probe" /tmp/probe_news.json
