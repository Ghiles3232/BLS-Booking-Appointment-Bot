"""
BLS Algeria Appointment Booking Automation
Uses Playwright to automate login and slot monitoring on algeria.blsspainglobal.com
"""
import os
import sys
import time
from pathlib import Path

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Import config - handle case sensitivity
try:
    from Data import (
        LOGIN_URL,
        BOOK_APPOINTMENT_URL,
        CHECK_INTERVAL_SECONDS,
        BROWSER_TYPE,
        HEADED,
        PAGE_TIMEOUT,
    )
except ImportError:
    from data import (
        LOGIN_URL,
        BOOK_APPOINTMENT_URL,
        CHECK_INTERVAL_SECONDS,
        BROWSER_TYPE,
        HEADED,
        PAGE_TIMEOUT,
    )


def get_credentials():
    """Get credentials from environment."""
    email = os.environ.get("BLS_EMAIL", "").strip()
    password = os.environ.get("BLS_PASSWORD", "").strip()
    return email, password


def login(page, email: str, password: str) -> bool:
    """Perform login on BLS Algeria site."""
    try:
        page.goto(LOGIN_URL, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")
        page.wait_for_load_state("networkidle", timeout=10000)
    except PlaywrightTimeout:
        print("  [WARN] Page load slow, continuing...")

    # Common BLS form selectors - try multiple patterns
    email_selectors = [
        'input[name="Email"]',
        'input[id="Email"]',
        'input[type="email"]',
        'input[placeholder*="mail" i]',
    ]
    password_selectors = [
        'input[name="Password"]',
        'input[id="Password"]',
        'input[type="password"]',
    ]
    submit_selectors = [
        'button[type="submit"]',
        'input[type="submit"]',
        'button:has-text("Verify")',
        'button:has-text("Login")',
        'button:has-text("Sign in")',
        'a:has-text("Verify")',
        'input[value="Verify"]',
        'input[value="Login"]',
    ]

    # Fill email
    email_filled = False
    for sel in email_selectors:
        try:
            el = page.locator(sel).first
            if el.count() > 0:
                el.fill(email)
                email_filled = True
                break
        except Exception:
            continue
    if not email_filled:
        print("  [ERROR] Could not find email field. Page may have changed.")
        return False

    # Fill password
    password_filled = False
    for sel in password_selectors:
        try:
            el = page.locator(sel).first
            if el.count() > 0:
                el.fill(password)
                password_filled = True
                break
        except Exception:
            continue
    if not password_filled:
        print("  [ERROR] Could not find password field.")
        return False

    # Submit
    for sel in submit_selectors:
        try:
            el = page.locator(sel).first
            if el.count() > 0:
                el.click()
                break
        except Exception:
            continue

    # Wait for navigation
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except PlaywrightTimeout:
        pass

    # Check if login succeeded (no login form visible, or dashboard/booking link)
    time.sleep(2)
    if "login" in page.url.lower() and page.locator('input[type="password"]').count() > 0:
        # Still on login - check for error message
        err = page.locator(".alert-danger, .error, .validation-summary-errors, [role=alert]").first
        if err.count() > 0:
            print(f"  [ERROR] Login failed: {err.text_content()[:200]}")
        else:
            print("  [ERROR] Login may have failed - still on login page.")
        return False

    print("  [OK] Login successful.")
    return True


def go_to_book_appointment(page) -> bool:
    """Navigate to the book appointment section."""
    try:
        # Try direct URL first
        page.goto(BOOK_APPOINTMENT_URL, timeout=PAGE_TIMEOUT, wait_until="domcontentloaded")
        page.wait_for_load_state("networkidle", timeout=15000)
        time.sleep(2)

        # Look for book appointment link if we're on dashboard
        book_links = [
            'a:has-text("Book Appointment")',
            'a:has-text("Book appointment")',
            'a:has-text("Schedule")',
            'a[href*="book"]',
            'a[href*="appointment"]',
        ]
        for sel in book_links:
            try:
                el = page.locator(sel).first
                if el.count() > 0:
                    el.click()
                    page.wait_for_load_state("networkidle", timeout=10000)
                    break
            except Exception:
                continue

        return True
    except Exception as e:
        print(f"  [ERROR] Navigating to booking: {e}")
        return False


def check_for_available_slots(page) -> bool:
    """Check if any appointment slots are available."""
    # Common patterns for available slots
    slot_selectors = [
        '[data-available="true"]',
        '.slot-available',
        '.available-slot',
        'button:has-text("Book")',
        'a:has-text("Select")',
        'input[type="radio"]:not([disabled])',
        '.calendar-day:not(.disabled)',
        '[class*="available"]',
    ]
    for sel in slot_selectors:
        try:
            count = page.locator(sel).count()
            if count > 0:
                return True
        except Exception:
            continue
    return False


def run_automation(email: str, password: str, continuous: bool = True):
    """Main automation loop: login, navigate, monitor for slots."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not HEADED)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )
        page = context.new_page()

        try:
            print("\n[*] Logging in...")
            if not login(page, email, password):
                return False

            print("[*] Navigating to book appointment...")
            if not go_to_book_appointment(page):
                return False

            print(f"[*] Monitoring for slots (check every {CHECK_INTERVAL_SECONDS}s). Press Ctrl+C to stop.\n")
            iteration = 0

            while True:
                iteration += 1
                print(f"  Check #{iteration}...", end=" ", flush=True)

                if check_for_available_slots(page):
                    print("\n\n*** SLOTS AVAILABLE! ***")
                    print("  Open the browser window and complete your booking manually.")
                    if not continuous:
                        break
                else:
                    print("No slots yet.")

                if not continuous:
                    break

                # Refresh and wait
                page.reload(wait_until="domcontentloaded")
                time.sleep(CHECK_INTERVAL_SECONDS)

        except KeyboardInterrupt:
            print("\n\n[*] Stopped by user.")
        finally:
            if HEADED:
                input("\nPress Enter to close browser...")
            browser.close()

    return True


def main():
    email, password = get_credentials()
    if not email or not password:
        print("ERROR: Set BLS_EMAIL and BLS_PASSWORD environment variables.")
        print("  Example: set BLS_EMAIL=your@email.com && set BLS_PASSWORD=yourpass")
        print("  Or create a .env file with:")
        print("    BLS_EMAIL=your@email.com")
        print("    BLS_PASSWORD=yourpass")
        sys.exit(1)

    run_automation(email, password, continuous=True)


if __name__ == "__main__":
    main()
