#!/bin/bash
# radar-tools "pmvolhist": the pre-market volume of the code-grade log's gap-ups vs their day -> radar-data probe_pmvolhist.json
set -e
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd && git show origin/radar-data:codegrade_log.json > /tmp/rd/codegrade_log.json
python3 radar/probe_pmvolhist.py /tmp/rd/codegrade_log.json /tmp/probe_pmvolhist.json
python3 radar/publish.py "pre-market volume history" /tmp/probe_pmvolhist.json
