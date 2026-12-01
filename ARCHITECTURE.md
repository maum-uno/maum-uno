# System Architecture: Lean AI Governance & Austere Infrastructure

> [Leer en español](./ARCHITECTURE.es.md)

This document explains—honestly and without buzzwords—how a non-programmer runs multiple independent web, e-commerce, and media projects from one local workstation and one modest Linux VPS, using AI coding agents safely without letting them hallucinate or break production.

---

## 1. The Starting Point

When people without a traditional software engineering background start building with AI agents, the usual bottleneck is not generating code—it is **controlling drift**:
* Agents invent facts, metrics, or root causes to sound helpful.
* Agents overwrite roadmaps or delete context when files grow long.
* Documentation duplicates across folders until two files contradict each other.
* Simple websites accumulate dozens of paid SaaS tools or fragile dependencies.

My background is 14+ years in technical translation and QA under ISO 9001 guidelines, combined with hands-on operations. Instead of trying to mimic an enterprise engineering team, I built a small, deterministic operating model grounded in five layers.

---

## 2. The Five Pillars

```mermaid
flowchart LR
    L0["Layer Zero (Immutable Safety & Honesty)"] --> Root["Root AGENTS.md (SSOT Matrix)"]
    Root --> Std["standards/ (IF -> THEN Manuals)"]
    Root --> Tools["tools/ (Stdlib & QA Scripts)"]
    Work["Local Workstation"] <-->|"Tailscale + Syncthing (.stignore)"| VPS["Linux VPS"]
    TG["Telegram HITL (Allowlist + os.killpg)"] --> VPS
    Tools --> Guard["task_guard.py (30% Deletion Guard)"]
```

### Pillar 1: Layered Governance & Single Source of Truth (SSOT)
Rather than stuffing one giant prompt file into every project, rules are split by responsibility so nothing drifts or duplicates:

1. **Layer Zero (Global Safety Invariants):** Immutable cross-project rules—operational honesty, read-only inspection lockdown, consent before destructive actions, and file-system confinement. See [`governance/AGENTS.layer0.example.md`](./governance/AGENTS.layer0.example.md).
2. **Root Orchestrator (`AGENTS.md` + SSOT Matrix):** Assigns one exclusive owner to each type of truth (Project Catalog vs. Infrastructure vs. Technical Manuals vs. Local Project Docs). See [`governance/AGENTS.root.example.md`](./governance/AGENTS.root.example.md).
3. **Canonical Technical Manuals (`standards/`):** Production rules written as binary `IF -> THEN` triggers learned from real failures (email dark-mode inversions, 4K hero crop math, `noindex` headers on staging). Agents are instructed to read the matching manual *before* editing code.

### Pillar 2: Operational Honesty & Circuit Breakers
Three simple rules eliminate most AI agent failures:
* **Verification questions are strictly read-only:** Asking *"does X exist?"* or *"did you run Y?"* locks the turn to inspection only—no silent "fixes" before reporting reality.
* **Refutation circuit breaker:** If a test disproves a hypothesis, the agent must halt and report instead of chaining trial-and-error edits.
* **Primary-source grounding:** Health, science, and policy claims must trace back to primary records or peer-reviewed literature (assisted by [`tools/pubmed_search.py`](./tools/pubmed_search.py)).

### Pillar 3: Survival Guardrails (`task_guard.py`)
AI agents occasionally truncate long Markdown roadmaps (`task.md`) when rewriting them. Every project maintains a paired `task_backup.md` and enforces a **30% deletion guard**:
* Before and after automated runs, line counts, byte sizes, and SHA-256 hashes are compared against `task_backup.md`.
* Any reduction exceeding 30% halts updates and preserves the backup intact for immediate recovery.
* Standalone implementation: [`tools/task_guard.py`](./tools/task_guard.py).

### Pillar 4: Austere Local + VPS Infrastructure
Instead of managed cloud orchestration, the entire workspace runs on:
* **One Windows workstation + one Linux VPS** connected over an encrypted **Tailscale** private mesh.
* **Real-time bidirectional mirroring via Syncthing**, strictly bounded by a root `.stignore` (see [`governance/stignore.example`](./governance/stignore.example)) so raw media, caches, `.git/`, and `.venv/` never saturate bandwidth or VPS disk.
* **Centralized secrets (`.env`):** Credentials live outside source folders and are never hardcoded into scripts.
* **Fail-closed Telegram HITL bridge (pattern):** Remote server tasks can be triggered from Telegram using a strict chat-ID whitelist, per-chat `asyncio.Lock` serialization (while keeping `/cancel` lock-free), isolated process groups (`start_new_session=True` + `os.killpg` reaping so cancelled jobs never leave orphan processes), and token-redacting log filters.

### Pillar 5: Zero-Bloat Tooling & Ethical Filtering
Shared utilities stick to Python's standard library wherever possible (or a single focused dependency like `Pillow` or `playwright`):
* [`tools/web_inspect.py`](./tools/web_inspect.py) — Headless Playwright check for HTTP status, JS console errors, broken assets, selector visibility, and mobile/desktop screenshots.
* [`tools/image_compositor.py`](./tools/image_compositor.py) — Alpha white-halo defringing, 4x supersampled micro-typography badges, and contact shadows using `Pillow`.
* [`tools/pubmed_search.py`](./tools/pubmed_search.py) — Zero-dependency NCBI Entrez E-utilities client returning structured metadata and abstracts.
* [`tools/task_guard.py`](./tools/task_guard.py) — Standalone integrity watchdog for Markdown roadmaps.

**What stays private by design:** Proxies, scrapers, hosting control bridges, and multi-domain fleet monitors are intentionally omitted here to avoid releasing dual-use automation tools.

---

## 3. Requesting Extended Manuals & Tools

Advanced production standards (high-performance WooCommerce concurrency & HPOS, dynamic Google Shopping / Meta feeds, transactional email DNS hardening, 3-tier SDLC parity, WhatsApp Open Graph geometry) and generalized operational utilities live in a **private repository (`maum-uno-extended`)**.

I grant read-only access selectively to **projects with a genuine positive impact** (ecological construction, ethical commerce, animal welfare, open education, non-exploitative health/wellbeing). If you are building something aligned, reach out via [LinkedIn](https://www.linkedin.com/in/mauromiceli) with a brief note on what you are working on.
