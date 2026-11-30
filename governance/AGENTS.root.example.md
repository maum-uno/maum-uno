# Workspace Hub — Root Orchestrator Standard (`AGENTS.md` Template)

> **Scope:** Root directory of a multi-project workspace.  
> **Universal Safety:** Cross-cutting safety, honesty, and consent rules live in **Layer Zero** (`~/.gemini/config/AGENTS.md` or equivalent). Do not duplicate them here.

---

## 1. Documentation Architecture & Single Source of Truth (SSOT) Matrix

To prevent documentation drift and contradictory rules across folders, assign one exclusive owner per domain:

| Document | Primary Role & Scope | What it Owns (SSOT) | What it MUST NOT Contain |
| :--- | :--- | :--- | :--- |
| **Layer Zero** | Universal Agent Safety | Confinement, `task.md` 30% guard, consent rules, circuit breakers, verification calibration. | Project lists, folder trees, CLI flags. |
| **Master Overview** (`MASTER_OVERVIEW.md`) | Ecosystem & Project Catalog | Directory map, business boundaries, live/staging URLs, tech stacks, links to project docs. | Server internals, shared credentials, technical manuals. |
| **Control Tower** (`GEMINI.md`) | Infrastructure & Shared Tools | Sync topology (`.stignore`), env variable names (never values), shared CLI tool catalog. | Project business copy or duplicated safety rules. |
| **Root Orchestrator** (`AGENTS.md`) | Hub-Level Protocol | Locality rules, Definition of Done for root maintenance, this SSOT matrix. | Duplicate tool flags or project specs. |
| **Technical Standards** (`standards/`) | Cross-Cutting Engineering Specs | `IF -> THEN` production checklists (SEO, responsive 4K, email rendering). | Client-specific logic or credentials. |
| **Project Docs** (`<project>/README.md`, `task.md`) | Local Project Architecture | Run commands, local dependencies, granular task tracking. | Sibling project rules or global standards. |

---

## 2. Principle of Locality

* **Strict Isolation:** Every top-level project folder is an independent technical entity. All scripts, fixes, and docs for a project stay inside that project's folder.
* **Zero Root Pollution:** Never drop one-off scripts or project notes into the workspace root.

---

## 3. Definition of Done (Hub Root Tasks)

A root-level maintenance task is complete only when:
1. Checkboxes are updated in `task.md` and synced to `task_backup.md`.
2. Structural changes are reflected in the single document that owns them (never duplicated across two files).
3. `python tools/task_guard.py --check` passes with zero integrity alerts.
