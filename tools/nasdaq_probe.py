#!/usr/bin/env python3
"""Can a GitHub job still read Nasdaq's data service? (Dec 22 2026: every call has timed out since Dec 16-17.)
Tries the two addresses the portal uses with several kinds of request and writes what each one got.
  python3 tools/nasdaq_probe.py <out.json>"""
import json, subprocess, sys, time, urllib.request

DAY = time.strftime("%Y-%m-%d")
URLS = {"calendar": f"https://api.nasdaq.com/api/calendar/earnings?date={DAY}",
        "list": "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25&offset=0&exchange=amex&download=true",
        "site": "https://www.nasdaq.com/market-activity/earnings"}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
FULL = ["-H", f"User-Agent: {UA}", "-H", "Accept: application/json, text/plain, */*", "-H", "Accept-Language: en-US,en;q=0.9",
        "-H", "Origin: https://www.nasdaq.com", "-H", "Referer: https://www.nasdaq.com/",
        "-H", 'sec-ch-ua: "Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"', "-H", "sec-ch-ua-mobile: ?0",
        "-H", 'sec-ch-ua-platform: "Windows"', "-H", "Sec-Fetch-Dest: empty", "-H", "Sec-Fetch-Mode: cors", "-H", "Sec-Fetch-Site: same-site"]
KINDS = {"curl http2 full headers": ["--http2", "--compressed"] + FULL,
         "curl http1.1 full headers": ["--http1.1", "--compressed"] + FULL,
         "curl http2 browser name only": ["--http2", "--compressed", "-H", f"User-Agent: {UA}", "-H", "Accept-Language: en-US,en;q=0.9"],
         "curl http1.1 tls1.2": ["--http1.1", "--tls-max", "1.2", "--compressed"] + FULL,
         "curl ipv4 http2": ["-4", "--http2", "--compressed"] + FULL,
         "curl plain": []}
out = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tries": []}
for name, url in URLS.items():
    for kind, args in KINDS.items():
        r = subprocess.run(["curl", "-s", "-m", "20", "-o", "/tmp/np_body", "-w", "%{http_code} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total} %{size_download} %{http_version}",
                            *args, url], capture_output=True, text=True)
        try:
            body = open("/tmp/np_body", errors="ignore").read()[:160]
        except Exception:
            body = ""
        out["tries"].append({"url": name, "kind": kind, "curl_exit": r.returncode, "result": r.stdout.strip(), "body": body})
    t0 = time.time()
    try:
        rq = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9",
                                                  "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"})
        with urllib.request.urlopen(rq, timeout=20) as f:
            b = f.read()
        res = f"200 {len(b)} bytes"
    except Exception as e:
        res = repr(e)[:160]
    out["tries"].append({"url": name, "kind": "python (as the jobs do)", "result": res, "seconds": round(time.time() - t0, 1)})
try:
    out["runner_ip"] = subprocess.run(["curl", "-s", "-m", "10", "https://api.ipify.org"], capture_output=True, text=True).stdout.strip()[:40]
except Exception:
    pass
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out)[:3000])
