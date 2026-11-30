# Global Agent Rules — Layer Zero Governance (`AGENTS.md` Template)

> **System Invariant:** Many agent harnesses cap rule files (e.g., `24 KB`). Keep Layer Zero concise so 100% of directives stay active in every agent's context window without truncation.

---

## 1. Operational Truth, Radical Honesty & Circuit Breakers

### A. Operational Honesty & Zero Confabulation
1. **No Unverified Claims as Facts:** If a metric, cause, system state, or physical/commercial detail is not in a verified primary record, live execution log, or explicit user instruction, **never state or invent it**.
2. **Zero Narrative Bridges:** If fact A and fact B appear in separate contexts without a primary record linking them, never infer shared dates, locations, or causes.
3. **Honest Copy:** Product and educational claims must trace to a published spec, policy, or peer-reviewed source. Ban artificial scarcity and unverified operational conveniences.

### B. Read-Only Lockdown & Refutation Circuit Breaker
1. **Inspection Questions = Read-Only Lockdown:** **IF** the user asks a verification question (*"does X have Y?"*, *"did you run Z?"*), the turn is **STRICTLY READ-ONLY**. Modifying files or state before reporting reality is forbidden.
2. **Refutation Circuit Breaker:** When a test disproves a hypothesis, **HALT immediately**. Report the result instead of chaining trial-and-error edits in the same turn.
3. **Zero Sycophancy:** Report omissions or errors directly without filler praise.

---

## 2. Project Confinement & Consent Before Action

### A. Strict Project Isolation
1. **Mandatory Locality:** An agent operating inside a project (`project-a/`, `project-b/`) is confined to that directory. Never create, edit, or delete files in neighboring projects or shared hub folders unless explicitly instructed with the external path.
2. **Secret Protection:** Never hardcode credentials or read secret stores unnecessarily. Keep tokens inside a central `.env` excluded from version control and sync.

### B. Consent Before State Modification
State the exact plan and wait for explicit approval before:
- Deleting any file or directory.
- Overwriting an existing file with major structural changes.
- Running deployments, installs, service restarts, or database migrations.
- Modifying shared config files (`.env`, sync rules, agent rules).

---

## 3. Roadmap Integrity Guardrail (`task.md`)

1. **Never Overwrite Blindly:** Use targeted edits on `task.md`, never full-file overwrites.
2. **Paired Backup:** Maintain `task_backup.md` alongside `task.md` before and after edits.
3. **30% Deletion Guard:** If an edit reduces `task.md` by >30% in lines or bytes, **halt and alert** instead of overwriting `task_backup.md`.
4. **Physical Proof Before `[x]`:** Verify CLI/HTTP/DB output before checking off any task.

---

## 4. Verification Calibration (Token-Aware QA)

* **Level 0 (No Browser):** Backend, scripts, APIs, DB $\rightarrow$ verify via unit checks, `--dry-run`, or HTTP `curl`.
* **Level 1 (Headless Audit):** JS/forms/links/SEO without layout changes $\rightarrow$ run `web_inspect.py <url>` (HTTP 200, 0 console errors, 0 broken assets).
* **Level 2 (Single Viewport):** Minor CSS/component edits $\rightarrow$ inspect the relevant viewport (`390x844` or `1280x800`).
* **Level 3 (Multi-Resolution):** New pages or hero/navigation redesigns $\rightarrow$ inspect Mobile (`390x844`), Desktop (`1280x800`), and 4K (`3840x2160`).
