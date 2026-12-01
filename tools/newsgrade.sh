#!/bin/bash
# radar-tools "newsgrade": the company-release rule and the contract reader replayed on the code-grade log -> radar-data probe_newsgrade.json
set -e
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && for f in stocks codegrade_log; do git show origin/radar-data:$f.json > /tmp/rd/$f.json; done
python3 radar/probe_newsgrade.py /tmp/rd/codegrade_log.json /tmp/rd/stocks.json /tmp/probe_newsgrade.json
python3 radar/publish.py "news grade replay" /tmp/probe_newsgrade.json
