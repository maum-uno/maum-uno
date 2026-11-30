#!/usr/bin/env python3
"""
task_guard.py — Zero-Dependency Roadmap Integrity Watchdog

Protects Markdown roadmap files (task.md) against accidental truncation or deletion
by AI coding agents. Compares current task.md files against paired task_backup.md
snapshots and blocks backup overwrites whenever bytes or lines shrink beyond a
configurable threshold (default: 30%).

Usage:
  python tools/task_guard.py [root_dir] [--check] [--dry-run] [--threshold 0.30]
"""

import os
import sys
import json
import hashlib
import argparse
from datetime import datetime

IGNORE_DIRS = {
    ".git", "node_modules", ".venv", "__pycache__", ".pytest_cache",
    ".stfolder", "Temp", "__backups",
}


def inspect_tasks(root_dir: str, threshold: float = 0.30, dry_run: bool = False, check_only: bool = False) -> int:
    """Scan root_dir for task.md files, verify against task_backup.md, and optionally sync backups."""
    inspected = 0
    alerts = 0
    synced = 0

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        if "task.md" not in files:
            continue

        inspected += 1
        task_path = os.path.join(root, "task.md")
        backup_path = os.path.join(root, "task_backup.md")
        rel_path = os.path.relpath(task_path, root_dir)

        with open(task_path, "r", encoding="utf-8", errors="replace") as f:
            task_content = f.read()

        task_bytes = len(task_content.encode("utf-8"))
        task_lines = len(task_content.splitlines())
        task_hash = hashlib.sha256(task_content.encode("utf-8")).hexdigest()

        if os.path.exists(backup_path):
            with open(backup_path, "r", encoding="utf-8", errors="replace") as f:
                backup_content = f.read()

            backup_bytes = len(backup_content.encode("utf-8"))
            backup_lines = len(backup_content.splitlines())

            bytes_ratio = task_bytes / backup_bytes if backup_bytes > 0 else 1.0
            lines_ratio = task_lines / backup_lines if backup_lines > 0 else 1.0
            min_allowed = 1.0 - threshold

            if bytes_ratio < min_allowed or lines_ratio < min_allowed:
                shrink_pct = (1.0 - min(bytes_ratio, lines_ratio)) * 100
                print(f"[ALERT] {rel_path} shrank by {shrink_pct:.1f}% vs backup!")
                print(f"        Lines: {task_lines} (backup: {backup_lines}) | Bytes: {task_bytes} (backup: {backup_bytes})")
                print("        Backup preserved untouched for recovery.")
                alerts += 1
                continue

            if task_content != backup_content and not check_only:
                if not dry_run:
                    with open(backup_path, "w", encoding="utf-8") as f:
                        f.write(task_content)
                print(f"[SYNC] Backup updated: {rel_path} ({task_lines} lines, SHA {task_hash[:8]})")
                synced += 1
        elif not check_only:
            if not dry_run:
                with open(backup_path, "w", encoding="utf-8") as f:
                    f.write(task_content)
            print(f"[INIT] Initial backup created: {rel_path} ({task_lines} lines)")
            synced += 1

    print(f"\nSummary: {inspected} inspected | {synced} synced | {alerts} alerts")
    return 1 if alerts > 0 else 0


def main():
    parser = argparse.ArgumentParser(description="Markdown roadmap (task.md) integrity guard (30% rule).")
    parser.add_argument("root", nargs="?", default=".", help="Workspace root directory to scan (default: .)")
    parser.add_argument("--check", action="store_true", help="Verify integrity only without updating task_backup.md")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without writing files")
    parser.add_argument("--threshold", type=float, default=0.30, help="Max allowed shrinkage ratio (default: 0.30)")

    args = parser.parse_args()
    root_dir = os.path.abspath(args.root)
    if not os.path.isdir(root_dir):
        print(f"Error: directory not found: {root_dir}", file=sys.stderr)
        sys.exit(2)

    exit_code = inspect_tasks(root_dir, threshold=args.threshold, dry_run=args.dry_run, check_only=args.check)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
