#!/usr/bin/env python3
"""Build a source-preserving UTC/BST event timeline from supplied logs."""
from __future__ import annotations
import csv
import re
import sys
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

data = Path(sys.argv[1])
out = Path(sys.argv[2])
bst = ZoneInfo("Europe/London")
rows = []

def add(dt, source_time, tz_label, source, event, detail):
    if dt.tzinfo is None:
        raise ValueError(f"Timezone missing for {source}: {source_time}")
    utc = dt.astimezone(timezone.utc)
    local = utc.astimezone(bst)
    rows.append({
        "time_utc": utc.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "time_bst": local.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "source_time": source_time,
        "source_timezone": tz_label,
        "source": source.strip(),
        "event": event.strip(),
        "detail": detail.strip(),
    })

net_re = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*(.*)$")
for line in (data / "Task3_Network_Log.txt").read_text(encoding="utf-8").splitlines():
    m = net_re.match(line)
    if m:
        ts, source, event, detail = m.groups()
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        add(dt, ts, "UTC", source, event, detail)

ir_re = re.compile(r"^(\d{2}:\d{2}:\d{2}) BST\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*(.*)$")
for line in (data / "Task4_Incident_Log_St Marys.txt").read_text(encoding="utf-8").splitlines():
    m = ir_re.match(line)
    if m:
        ts, source, event, detail = m.groups()
        dt = datetime.strptime("2026-09-17 " + ts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=bst)
        add(dt, ts, "BST", source, event, detail)

mem = (data / "Task3_MemoryDump_Notes.txt").read_text(encoding="utf-8")
in_timeline = False
for line in mem.splitlines():
    if line.strip().startswith("[11] TIMELINE FRAGMENTS"):
        in_timeline = True
        continue
    if in_timeline and line.strip().startswith("[12]"):
        break
    if in_timeline:
        m = re.match(r"^(\d{2}:\d{2}:\d{2})\s+-\s+(.*)$", line.strip())
        if m:
            ts, detail = m.groups()
            dt = datetime.strptime("2026-09-17 " + ts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=bst)
            add(dt, ts, "BST", "Task3_MemoryDump_Notes.txt", "TIMELINE", detail)

eml = BytesParser(policy=policy.default).parsebytes((data / "Task3_Phish_Alert.eml").read_bytes())
for value in eml.get_all("Date", []):
    dt = parsedate_to_datetime(value)
    add(dt, value, "Email Date header", "Task3_Phish_Alert.eml", "MESSAGE_DATE", "Sender-supplied Date header")
for value in eml.get_all("Received", []):
    date_part = value.rsplit(";", 1)[-1].strip()
    try:
        dt = parsedate_to_datetime(date_part)
        add(dt, date_part, "Received header timezone", "Task3_Phish_Alert.eml", "RECEIVED", value)
    except (TypeError, ValueError):
        pass

rows.sort(key=lambda r: datetime.strptime(r["time_utc"], "%Y-%m-%d %H:%M:%S %Z").replace(tzinfo=timezone.utc))
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} normalised events to {out}")
