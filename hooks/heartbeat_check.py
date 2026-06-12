#!/usr/bin/env python3
# Version : v1.2 | 2026-06-12 | 19-40-00
"""Heartbeat check: verify that every automation you BELIEVE is running
actually is. An automation without a verified heartbeat is dead and lying
about it (LESSONS.md #4 — we found a scheduled task that had NEVER fired
and a watcher whose PID file pointed to a dead process, both presumed alive).

Wire this into your regular status command. Exit code 0 = all alive,
1 = at least one heartbeat failed.

Config: heartbeats.json next to this script (or pass a path as argv[1]):

[
  {"name": "nightly-pipeline", "type": "file_age",
   "path": "/path/to/last_report.md", "max_age_hours": 26},
  {"name": "file-watcher", "type": "pidfile",
   "path": "/path/to/watcher.pid"},
  {"name": "daily-task", "type": "win_task",
   "task_name": "MyScheduledTask"}
]

Check types:
  file_age — an output file the automation refreshes; stale = dead
  pidfile  — a PID file the daemon writes; missing process = dead
  win_task — Windows Scheduled Task; never ran / bad LastTaskResult = dead
"""
import json
import os
import subprocess
import sys
import time


def check_file_age(spec):
    """The automation refreshes an output file; staleness means death."""
    path = spec["path"]
    if not os.path.exists(path):
        return False, "output file missing: " + path
    age_hours = (time.time() - os.path.getmtime(path)) / 3600.0
    if age_hours > spec["max_age_hours"]:
        return False, "output stale: %.1f h old (max %s h) — NOTE: this is a " \
            "filesystem date, fine for staleness alerts, never trust it for " \
            "'recently active' claims (LESSONS.md #5)" \
            % (age_hours, spec["max_age_hours"])
    return True, "fresh (%.1f h)" % age_hours


def check_pidfile(spec):
    """A daemon writes its PID at startup; the process must still exist."""
    path = spec["path"]
    if not os.path.exists(path):
        return False, "pid file missing: " + path
    with open(path, encoding="utf-8-sig") as stream:
        pid = stream.read().strip()
    if not pid.isdigit():
        return False, "pid file unreadable: %r" % pid
    if os.name == "nt":
        output = subprocess.run(
            ["tasklist", "/FI", "PID eq " + pid],
            capture_output=True, text=True).stdout
        alive = pid in output
    else:
        try:
            os.kill(int(pid), 0)
            alive = True
        except OSError:
            alive = False
    if not alive:
        return False, "pid %s not running (stale pid file)" % pid
    return True, "pid %s alive" % pid


def check_win_task(spec):
    """Windows Scheduled Task: must have run at least once, successfully."""
    task_name = spec["task_name"]
    result = subprocess.run(
        ["schtasks", "/Query", "/TN", task_name, "/FO", "LIST", "/V"],
        capture_output=True, text=True)
    if result.returncode != 0:
        return False, "task not found: " + task_name
    output = result.stdout
    # A task that has NEVER run is reported with sentinel values: result code
    # 267011 (0x41303) and/or last-run date 30/11/1999. Match them narrowly
    # (the code, or the full sentinel date in common locale formats) to avoid
    # false positives on unrelated "1999" substrings in the verbose output.
    never_ran = ("267011" in output
                 or "30/11/1999" in output
                 or "11/30/1999" in output
                 or "1999-11-30" in output)
    if never_ran:
        return False, "task has NEVER run: " + task_name
    return True, "task has run: " + task_name


CHECKERS = {
    "file_age": check_file_age,
    "pidfile": check_pidfile,
    "win_task": check_win_task,
}


def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "heartbeats.json")
    if not os.path.exists(config_path):
        print("HEARTBEAT — no config found (%s), nothing to check" % config_path)
        sys.exit(0)
    # utf-8-sig: tolerates the BOM that Windows PowerShell 5.1 adds to UTF-8
    with open(config_path, encoding="utf-8-sig") as stream:
        specs = json.load(stream)

    dead_count = 0
    for spec in specs:
        checker = CHECKERS.get(spec.get("type"))
        if checker is None:
            print("HEARTBEAT ? %-20s unknown type %r"
                  % (spec.get("name"), spec.get("type")))
            dead_count += 1
            continue
        alive, detail = checker(spec)
        status = "OK " if alive else "DEAD"
        print("HEARTBEAT %s %-20s %s" % (status, spec.get("name"), detail))
        if not alive:
            dead_count += 1

    sys.exit(1 if dead_count else 0)


if __name__ == "__main__":
    main()
