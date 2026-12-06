#!/bin/bash
# The Alert log job's step (alertlog.yml; radar-tools cmd alertlog on a test branch): save the day's alerts.json from
# radar-data, rebuild logs/alerts/alerts_log.xlsx (radar/alert_log.py) and push to the branch the job runs on.
set -e
pip install --quiet openpyxl
git config user.name "radar-bot"; git config user.email "radar-bot@users.noreply.github.com"
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
git show origin/radar-data:alerts.json > /tmp/alerts.json
# a few days of main's history: the ranks the alerts saw come from the launch.json of that morning (alert_log.py)
git fetch -q --shallow-since="$(date -u -d '8 days ago' +%Y-%m-%d)" origin "$GITHUB_REF_NAME" || echo "history fetch failed: ranks from the file on disk"
python3 radar/alert_log.py /tmp/alerts.json logs/alerts
git add logs/alerts
if git diff --cached --quiet; then echo "No change."; exit 0; fi
git commit -q -m "alert log $(python3 -c 'import json;print(json.load(open("/tmp/alerts.json"))["date"])')"
for i in 1 2 3 4; do
  if git pull -q --rebase origin "$GITHUB_REF_NAME" && git push -q origin "HEAD:$GITHUB_REF_NAME"; then exit 0; fi
  sleep $((i * 10))
done
exit 1
