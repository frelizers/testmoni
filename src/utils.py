import os
import random
import time
from datetime import datetime

import requests

def solve_2captcha_captcha(page, api_key=None, timeout=300):
    """Detect and solve captcha using 2Captcha API
    Returns True if captcha solved, False otherwise
    """
    # Get API key from environment if not provided
    if api_key is None:
        api_key = os.environ.get("TWOCAPTCHA_KEY", "")
    if not api_key:
        return False

    # Detect captcha type
    site_key = None
    captcha_url = page.url

    # Try to find reCAPTCHA site key
    try:
        recaptcha_el = page.query_selector("[data-sitekey]")
        if recaptcha_el:
            site_key = recaptcha_el.get_attribute("data-sitekey")
            captcha_type = "userrecaptcha"
        else:
            # Check for hCaptcha
            hcaptcha_el = page.query_selector("[data-sitekey]")
            if hcaptcha_el:
                site_key = hcaptcha_el.get_attribute("data-sitekey")
                captcha_type = "hcaptcha"
            else:
                # Generic captcha detection
                captcha_type = "auto"
    except Exception:
        pass

    # If no site key found, try to extract from page source
    if not site_key:
        try:
            html = page.content()
            import re
            # reCAPTCHA
            match = re.search(r'data-sitekey="([^"]+)"', html)
            if match:
                site_key = match.group(1)
                captcha_type = "userrecaptcha"
            else:
                # Check for hcaptcha in script
                match = re.search(r'hcaptcha\.com/1/[a-z]/api\.js\?sitekey=([^&"\']+)', html)
                if match:
                    site_key = match.group(1)
                    captcha_type = "hcaptcha"
        except Exception:
            pass

    if not site_key:
        return False

    # Submit captcha to 2Captcha
    try:
        submit_url = "https://2captcha.com/in.php"
        params = {
            "key": api_key,
            "method": captcha_type,
            "sitekey": site_key,
            "pageurl": captcha_url,
            "json": 1,
        }
        resp = requests.post(submit_url, data=params, timeout=30)
        result = resp.json()

        if result.get("status") != 1:
            return False

        task_id = result.get("request")
        if not task_id:
            return False

        # Poll for result
        start_time = time.time()
        while time.time() - start_time < timeout:
            time.sleep(5)
            res_url = f"https://2captcha.com/res.php?key={api_key}&action=get&id={task_id}&json=1"
            res_resp = requests.get(res_url, timeout=30)
            res_data = res_resp.json()

            if res_data.get("status") == 1:
                token = res_data.get("request")
                if not token:
                    continue

                # Inject token into page
                try:
                    page.evaluate(f"""
                        () => {{
                            const textarea = document.querySelector('textarea[name="g-recaptcha-response"]');
                            if (textarea) textarea.value = "{token}";
                            if (typeof window.onCaptchaSuccess === 'function') {{
                                window.onCaptchaSuccess("{token}");
                            }}
                        }}
                    """)
                    time.sleep(2)
                    return True
                except Exception:
                    return False
            elif res_data.get("request") == "CAPCHA_NOT_READY":
                continue
            else:
                # ERROR - return False
                return False

    except Exception:
        pass

    return False

def human_scroll(page):
    """Gradual human-like scrolling with pauses and natural corrections"""
    steps = random.randint(6, 12)
    for i in range(steps):
        if random.random() < 0.15:
            delta = -random.randint(60, 180)  # occasional scroll up
        else:
            delta = random.randint(80, 350)
        page.mouse.wheel(0, delta)
        time.sleep(random.uniform(0.3, 1.2))
        if random.random() < 0.18:
            time.sleep(random.uniform(1.0, 3.0))  # hesitation pause

def random_click(page):
    """Click an element with random offset"""
    candidates = page.query_selector_all("a, [class*='ad'], iframe, button")
    if not candidates:
        return False
    el = random.choice(candidates)
    try:
        box = el.bounding_box()
        if box:
            x = box["x"] + random.uniform(5, box["width"] - 5)
            y = box["y"] + random.uniform(5, box["height"] - 5)
            page.mouse.click(x, y)
            return True
    except Exception:
        pass
    try:
        el.click()
        return True
    except Exception:
        return False

def is_captcha(page):
    """Detect captcha on page"""
    from data import CAPTCHA_SELECTORS, CAPTCHA_TEXT
    for sel in CAPTCHA_SELECTORS:
        try:
            if page.query_selector(sel):
                return True
        except Exception:
            pass
    try:
        body = page.inner_text("body").lower()
        for t in CAPTCHA_TEXT:
            if t in body:
                return True
    except Exception:
        pass
    return False

def dismiss_dialog(page):
    """Dismiss native permission dialogs"""
    for sel in ('button:has-text("Block")', 'button:has-text("Allow")',
                'button:has-text("Dismiss")', 'button:has-text("Close")',
                '[aria-label="Close"]', '[role="button"]:has-text("×")'):
        try:
            btn = page.query_selector(sel)
            if btn:
                btn.click(timeout=2000)
                time.sleep(0.5)
                return True
        except Exception:
            pass
    return False

def check_proxy(page):
    """Verify proxy via checkmyip.com and return IP (fast, 600 req/min)"""
    try:
        page.goto("https://checkmyip.com/ip", timeout=15000, wait_until="domcontentloaded")
        time.sleep(1)
        ip = "n/a"
        try:
            ip = page.inner_text("body") or "n/a"
            ip = ip.strip().split("\n")[0].strip()[:45]
        except Exception:
            pass
        return ip if ip else "n/a"
    except Exception:
        return "n/a"

def wait_for_heartbeat(last_signal, timeout=30):
    """Check if heartbeat signal received within timeout"""
    return (time.time() - last_signal) < timeout

def find_bluesky_link(page):
    """Find external Adsterra link inside Bluesky post DOM"""
    candidates = []
    try:
        anchors = page.query_selector_all("a[href^='http']")
        for a in anchors:
            href = a.get_attribute("href") or ""
            if "bsky.app" in href or "bsky.social" in href:
                continue
            if any(d in href for d in [".org", ".com", ".net", ".io", ".co"]):
                candidates.append(href)
    except Exception:
        pass
    if candidates:
        return random.choice(candidates)
    return None

def open_bluesky_post(page, url):
    """Open Bluesky post and navigate to embedded Adsterra link"""
    page.goto(url, timeout=30000, wait_until="domcontentloaded")
    time.sleep(random.uniform(2, 5))

    found = find_bluesky_link(page)
    if not found:
        return False

    try:
        page.goto(found, timeout=30000, wait_until="domcontentloaded")
        time.sleep(random.uniform(1.5, 4))
        return True
    except Exception:
        return False