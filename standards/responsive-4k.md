# Canonical Technical Manual: 4K/Ultrawide Responsive Design, Photographic Framing & Layout

> **Scope:** Frontend CSS layouts, Hero Banners, and responsive media across web projects. Governed by Layer Zero.

---

## 0. Executive Invariants & Negative Triggers

1. **IF** setting Hero Banner vertical height -> **THEN** always bound `vh` with `clamp()` (e.g., `min-height: clamp(420px, 48vh, 620px);`). **NEVER use unbounded `min-height: 52vh` or `60vh`** (on a `3840x2160` 4K display, `52vh` balloons to `1,123 px` of empty dead space).
2. **IF** using `background-size: cover` on a widescreen Hero Banner -> **THEN** prefer native horizontal (`16:9` / `16:10`) assets. If a vertical (`3:4` or `9:16`) photo must be used, lock `background-position` strictly inside the **Neutral Safe Zone (`center 45%` to `center 55%`)**. **NEVER use extreme offsets (`> 60%` or `< 35%`)**, which double their pixel displacement on 4K (`-2,998 px` vs `-1,499 px` on 1080p) and eject the subject out of frame.
3. **IF** a vertical photo contains critical full-body/vertical details that cannot be cropped -> **THEN** use a **2-Column Split Hero** (text/CTA left, constrained image right) instead of a full-bleed `cover` background.
4. **IF** blending a Hero bottom edge into a light/solid section via `linear-gradient` -> **THEN** start the solid background fade at **`82%` or lower** (`rgba(0,0,0,0.45) 82%, var(--bg-primary) 100%`), **never at `65%`** (which creates ~385 px of opaque "white fog" over the lower third on 4K).
5. **IF** delivering a major frontend layout/hero/navigation task -> **THEN** verify with Playwright across **Mobile (`390x844`)**, **Desktop (`1280x800` / `1920x1080`)**, and **4K (`3840x2160`)**.

---

## 1. The Math of `background-size: cover` on 1080p vs. 4K UHD

For a vertical `3:4` photo (`4320x5760 px`, ratio `0.75`) inside a `52vh` container, rendered height is `H_r = W_c / 0.75`, vertical overflow is `Delta_H = H_r - H_c`, and top offset for `background-position: center Y%` is `-(Y / 100) * Delta_H`:

| Metric | FullHD (`1920x1080`) | 4K UHD (`3840x2160`) | Impact of `center 75%` Offset |
| :--- | :--- | :--- | :--- |
| **Container (`W_c x H_c`)** | `1,920 x 561 px` | `3,840 x 1,123 px` | — |
| **Rendered Height (`H_r`)** | `2,560 px` | `5,120 px` | — |
| **Hidden Overflow (`Delta_H`)** | `1,999 px` | `3,997 px` | **Top offset doubles from `-1,499 px` to `-2,998 px`**, ejecting the subject on 4K. |

---

## 2. Canonical CSS Patterns for Hero Banners

```css
.subpage-hero {
  /* 1. Bounded fluid height: 420px min on mobile, 48vh on laptop, capped at 620px on 2K/4K */
  min-height: clamp(420px, 48vh, 620px);

  /* 2. Compact bottom gradient falloff (82% -> 100%) to prevent 4K white fog washout */
  background-image:
    linear-gradient(180deg, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0.45) 82%, var(--bg-primary) 100%),
    url('hero-16x9.webp');
  background-size: cover;

  /* 3. Neutral Safe Zone framing (45% - 55%) */
  background-position: center 52%;
}
```

---

## 3. Multi-Resolution Playwright Verification Snippet

```python
from playwright.sync_api import sync_playwright

VIEWPORTS = [("mobile", 390, 844), ("fullhd", 1920, 1080), ("2k", 2560, 1440), ("4k", 3840, 2160)]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for name, w, h in VIEWPORTS:
        page = browser.new_page(viewport={"width": w, "height": h})
        page.goto("https://target-domain.com/", wait_until="networkidle")
        page.screenshot(path=f"audit_{name}.png", clip={"x": 0, "y": 0, "width": w, "height": min(h, 900)})
        page.close()
    browser.close()
```

---

## 4. Delivery Checklist

- [ ] Hero uses native `16:9` asset, Split Hero, or vertical photo locked in the `45%-55%` Neutral Safe Zone.
- [ ] Banner height is capped with `clamp(420px, 48vh, 620px)`.
- [ ] Bottom overlay gradient preserves `>= 80%` clear photo visibility before fading to `--bg-primary`.
- [ ] Verified at Mobile (`390x844`), Desktop (`1920x1080`), and 4K (`3840x2160`) with zero horizontal overflow (`scrollWidth <= clientWidth`).
