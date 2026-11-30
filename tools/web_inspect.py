#!/usr/bin/env python3
"""
Universal Web & Visual Inspector (Playwright)
Validates web pages without guesswork: HTTP status, JS console errors,
failed network requests, selector visibility, and visual screenshots.

Usage:
  python tools/web_inspect.py <url> [--mobile] [--desktop] [--full-page] [--screenshot path.png] [--check selector] [--wait seconds]

Examples:
  python tools/web_inspect.py https://example.com --mobile
  python tools/web_inspect.py https://example.com --check ".site-header"
  python tools/web_inspect.py http://localhost:8000 --screenshot previews/home.png --full-page
"""

import sys
import os
import time
import argparse
from urllib.parse import urlparse

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("[!] Error: Playwright is not installed in the active Python environment.", file=sys.stderr)
    print("    Run: pip install playwright && playwright install chromium", file=sys.stderr)
    sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Universal Playwright web inspection and visual audit tool."
    )
    parser.add_argument("url", help="Target URL or local file URI (e.g. https://example.com, http://localhost:8000)")
    parser.add_argument("--mobile", action="store_true", help="Emulate mobile viewport (390x844)")
    parser.add_argument("--desktop", action="store_true", help="Emulate desktop viewport (1280x800, default)")
    parser.add_argument("--full-page", action="store_true", help="Capture full scrollable page screenshot")
    parser.add_argument("--screenshot", default=None, help="Output screenshot path (default: ./previews/preview_<domain>_<mode>.png)")
    parser.add_argument("--check", default=None, help="CSS selector that must be present and visible")
    parser.add_argument("--timeout", type=int, default=30000, help="Navigation timeout in ms (default: 30000)")
    parser.add_argument("--wait", type=float, default=1.0, help="Wait time in seconds after load before capturing (default: 1.0)")
    return parser.parse_args()


def main():
    args = parse_args()
    target_url = args.url

    is_mobile = args.mobile
    viewport = {"width": 390, "height": 844} if is_mobile else {"width": 1280, "height": 800}
    user_agent = (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1"
        if is_mobile
        else "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )

    screenshot_path = args.screenshot
    if not screenshot_path:
        previews_dir = os.path.join(os.getcwd(), "previews")
        os.makedirs(previews_dir, exist_ok=True)
        domain = urlparse(target_url).netloc or "local"
        clean_domain = domain.replace(":", "_")
        mode = "mobile" if is_mobile else "desktop"
        screenshot_path = os.path.join(previews_dir, f"preview_{clean_domain}_{mode}.png")
    else:
        screenshot_path = os.path.abspath(screenshot_path)
        os.makedirs(os.path.dirname(screenshot_path) or ".", exist_ok=True)

    print("=" * 65)
    print("Web & Visual Inspector (Playwright)")
    print(f"Target:     {target_url}")
    print(f"Viewport:   {viewport['width']}x{viewport['height']} ({'Mobile' if is_mobile else 'Desktop'})")
    print(f"Screenshot: {screenshot_path}")
    print("=" * 65)

    console_errors = []
    failed_requests = []
    start_time = time.time()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport=viewport,
            user_agent=user_agent,
            ignore_https_errors=True,
        )
        page = context.new_page()

        page.on(
            "console",
            lambda msg: console_errors.append(f"[{msg.type.upper()}] {msg.text}") if msg.type == "error" else None,
        )
        page.on("pageerror", lambda err: console_errors.append(f"[UNCAUGHT] {err}"))

        def handle_response(response):
            if response.status >= 400 and response.request.resource_type in ["stylesheet", "script", "image", "font", "document"]:
                failed_requests.append(f"HTTP {response.status} -> {response.url[:90]}")

        page.on("response", handle_response)

        try:
            print(f"[*] Navigating to {target_url}...")
            response = page.goto(target_url, wait_until="domcontentloaded", timeout=args.timeout)
            http_status = response.status if response else 0
            page_title = page.title()
            time.sleep(args.wait)
            elapsed = time.time() - start_time
            print(f"[+] HTTP Status: {http_status} | Page Title: \"{page_title[:60]}\" ({elapsed:.2f}s)")
        except Exception as e:
            print(f"[-] Navigation Error: {e}", file=sys.stderr)
            browser.close()
            sys.exit(1)

        selector_ok = True
        if args.check:
            print(f"[*] Checking required selector: '{args.check}'...")
            try:
                elem = page.locator(args.check).first
                if elem.is_visible():
                    print(f"  [+] Selector '{args.check}' is VISIBLE on page.")
                else:
                    print(f"  [-] Selector '{args.check}' is present in DOM but NOT VISIBLE.", file=sys.stderr)
                    selector_ok = False
            except Exception as se:
                print(f"  [-] Selector '{args.check}' was NOT FOUND: {se}", file=sys.stderr)
                selector_ok = False

        try:
            os.makedirs(os.path.dirname(screenshot_path) or ".", exist_ok=True)
            page.screenshot(path=screenshot_path, full_page=args.full_page)
            print(f"[+] Screenshot captured: {screenshot_path}")
        except Exception as sce:
            print(f"[-] Failed to capture screenshot: {sce}", file=sys.stderr)

        browser.close()

    print("\n" + "-" * 65)
    print("INSPECTION AUDIT RESULTS")
    print("-" * 65)
    print(f"HTTP Status:       {http_status} {'OK' if 200 <= http_status < 400 else 'FAIL'}")
    print(f"Console Errors:    {len(console_errors)}")
    for err in console_errors[:5]:
        print(f"    - {err[:120]}")

    print(f"Broken Resources:  {len(failed_requests)}")
    for req in failed_requests[:5]:
        print(f"    - {req}")

    if args.check:
        print(f"Selector Check:    {'PASS' if selector_ok else 'FAIL'}")

    print("=" * 65)

    if http_status >= 400 or (args.check and not selector_ok):
        sys.exit(1)
    if console_errors:
        print("[!] Warning: Inspection completed with console errors.", file=sys.stderr)
    else:
        print("Visual and functional audit passed.")
    sys.exit(0)


if __name__ == "__main__":
    main()
