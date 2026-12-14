import os
import random
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from data import ADSTERRA, BLUESKY, REGIONS
from logs import log, human_sleep
from ports import random_port, STICKY_HOST
from profile import pick_device, pick_country, build_profile
from utils import human_scroll, random_click, is_captcha, dismiss_dialog, check_proxy, open_bluesky_post, solve_2captcha_captcha
from capture import save_env, save_port

TIER = os.environ.get("COMPUTE_TIER", "2")
TASK_COUNT = int(os.environ.get("TASK_COUNT", "1"))  # Default 1 task per job
REGION_MODE = os.environ.get("REGION_MODE", "random")
# Parse countries list from env (comma separated)
COUNTRIES_LIST = [c.strip().lower() for c in os.environ.get("COUNTRIES", "").split(",") if c.strip()]
DEVICE_MODE = os.environ.get("DEVICE", os.environ.get("DEVICE_MODE", "random"))
CLICK_TARGET = int(os.environ.get("CLICK_TARGET", "0") or "0")
SOURCE_MIX = os.environ.get("SOURCE_MIX", "adsterra")
RANDOM_CLICK = os.environ.get("RANDOM_CLICK", "off").lower()  # yes/off
AD_CLICK = os.environ.get("AD_CLICK", "off").lower()  # yes/off

# Device counts (manual mode)
ANDROID_COUNT = int(os.environ.get("ANDROID_COUNT", "0") or "0")
IPHONE_COUNT = int(os.environ.get("IPHONE_COUNT", "0") or "0")
DESKTOP_COUNT = int(os.environ.get("DESKTOP_COUNT", "0") or "0")

# Session time logic (in seconds)
# Scrolling mode: 60-120 sec (1-2 min)
# Ad click mode: 180-240 sec (3-4 min)
# Max limit: 300 sec (5 min)
if AD_CLICK == "yes":
    SESSION_MIN = int(os.environ.get("SESSION_MIN", "180"))  # 3 min
    SESSION_MAX = int(os.environ.get("SESSION_MAX", "240"))  # 4 min
else:
    SESSION_MIN = int(os.environ.get("SESSION_MIN", "60"))   # 1 min
    SESSION_MAX = int(os.environ.get("SESSION_MAX", "120"))  # 2 min
MAX_SESSION = 300  # 5 min max

START_DELAY_MAX = int(os.environ.get("START_DELAY_MAX", "20"))
SCREENSHOT_INTERVAL = int(os.environ.get("SCREENSHOT_INTERVAL", "3"))
JOB_INDEX = int(os.environ.get("JOB_INDEX", "0") or "0")
RUN_ID = int(os.environ.get("RUN_ID", "0") or "0")
REPO_NAME = os.environ.get("GITHUB_REPO", "repo")

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)
FRAMES = OUTPUT / "frames"
FRAMES.mkdir(exist_ok=True)
MEDIA = OUTPUT / "media"
MEDIA.mkdir(exist_ok=True)


def pick_link(source):
    if source == "bluesky" and BLUESKY:
        return random.choice(BLUESKY)
    # Default: Adsterra (sirf yahi use hoga)
    return random.choice(ADSTERRA)


def run_job(job_id, tier, country, device, click_target, task_index=0, brand=None):
    log(tier, f"job {job_id} started, warmup {random.randint(5, START_DELAY_MAX)}s")
    time.sleep(random.uniform(3, START_DELAY_MAX))

    link = pick_link(SOURCE_MIX)
    profile = build_profile(device, country, tier, brand=brand)
    profile["link"] = link  # env.txt me link save karne ke liye

    # Port selection - random port per job (IP har baar naya milega)
    port = random_port()
    # Port file turant likho (taake crash hone par bhi IP release ho sake)
    save_port(port, f"{PROXY_USER};country={country.upper()};refreshMinutes=9")
    log(tier, "connection established")

    with sync_playwright() as p:
        proxy_cfg = {
            "server": f"http://{STICKY_HOST}:{port}",
            "username": f"{PROXY_USER};country={country.upper()}",  # IP + country match
            "password": PROXY_KEY,
        }
        # Browser engine select karo (UA ke hisaab se)
        chosen = profile["browser"]
        try:
            if chosen == "firefox":
                browser = p.firefox.launch(
                    headless=False,
                    proxy=proxy_cfg,
                )
            elif chosen == "safari":
                browser = p.webkit.launch(
                    headless=False,
                    proxy=proxy_cfg,
                )
            else:  # chrome / edge / opera -> chromium
                channel = "chrome" if chosen == "chrome" else "msedge"
                browser = p.chromium.launch(
                    channel=channel,
                    headless=False,
                    proxy=proxy_cfg,
                    args=["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"],
                )
        except Exception:
            # Fallback: bundled chromium (hamesha available)
            browser = p.chromium.launch(
                headless=False,
                proxy=proxy_cfg,
                args=["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"],
            )

        context = browser.new_context(
            user_agent=profile["ua"],
            viewport=profile["viewport"],
            has_touch=profile["touch"] > 0,
            locale=profile["lang"],
            timezone_id=profile["tz"],
            device_scale_factor=profile["dpr"],
            ignore_https_errors=True,
            record_video_dir=str(MEDIA),
            record_video_size=profile["viewport"],
        )
        page = context.new_page()

        loaded = False
        proxy_ip = "n/a"
        try:
            proxy_ip = check_proxy(page)
            dismiss_dialog(page)

            if link.startswith("https://bsky.app"):
                log(tier, "post loading")
                if open_bluesky_post(page, link):
                    log(tier, "post opened")
                else:
                    log(tier, "post empty")
            else:
                page.goto(link, timeout=30000, wait_until="domcontentloaded")

            loaded = True
            log(tier, "page loaded")
        except Exception as e:
            log(tier, f"open failed: {str(e)[:120]}")
            # Retry once on failure
            try:
                log(tier, "retrying link load...")
                page.goto(link, timeout=30000, wait_until="domcontentloaded")
                loaded = True
                log(tier, "page loaded on retry")
            except Exception as e2:
                log(tier, f"retry failed: {str(e2)[:120]}")

        if loaded:
            # Captcha check before automation starts (ads may require captcha on open)
            if is_captcha(page):
                log(tier, "captcha detected, solving")
                solved = solve_2captcha_captcha(page)
                if solved:
                    log(tier, "captcha solved, starting automation")
                else:
                    log(tier, "captcha solve failed, continuing anyway")

            session_len = random.randint(SESSION_MIN, SESSION_MAX)
            t0 = time.time()
            next_shot = t0 + SCREENSHOT_INTERVAL
            click_done = False
            click_at = random.uniform(20, min(60, session_len * 0.7)) if click_target > 0 else None
            random_click_done = False
            random_click_at = random.uniform(10, min(40, session_len * 0.5)) if RANDOM_CLICK == "yes" else None
            ad_click_done = False
            ad_click_at = random.uniform(5, min(30, session_len * 0.3)) if AD_CLICK == "yes" else None

            while (elapsed := time.time() - t0) < session_len:
                if time.time() >= next_shot:
                    try:
                        page.screenshot(path=str(FRAMES / f"{int(elapsed):04d}s.png"), timeout=5000)
                    except Exception:
                        pass
                    next_shot += SCREENSHOT_INTERVAL

                if click_at and not click_done and elapsed >= click_at:
                    click_done = True
                    try:
                        if random_click(page):
                            log(tier, "interaction recorded")
                    except Exception:
                        pass

                if random_click_at and not random_click_done and elapsed >= random_click_at:
                    random_click_done = True
                    try:
                        if random_click(page):
                            log(tier, "random click recorded")
                    except Exception:
                        pass

                if ad_click_at and not ad_click_done and elapsed >= ad_click_at:
                    ad_click_done = True
                    try:
                        # Ad pe click karke new page open karo
                        ad_selectors = ["a[href*='ad']", "[class*='ad']", "[data-ad]", "iframe[src*='ad']", ".advert", ".sponsor"]
                        ad_clicked = False
                        for sel in ad_selectors:
                            try:
                                ads = page.query_selector_all(sel)
                                if ads:
                                    ad = random.choice(ads)
                                    box = ad.bounding_box()
                                    if box:
                                        x = box["x"] + random.uniform(10, box["width"] - 10)
                                        y = box["y"] + random.uniform(10, box["height"] - 10)
                                        page.mouse.click(x, y)
                                        ad_clicked = True
                                        break
                            except Exception:
                                pass
                        
                        if ad_clicked:
                            log(tier, "ad clicked, waiting for new page")
                            time.sleep(random.uniform(2, 4))
                            
                            # New page check karo
                            new_pages = context.pages
                            if len(new_pages) > 1:
                                new_page = new_pages[-1]
                                log(tier, "new page opened")
                                
                                # Naye page pe captcha check karo (ads often require captcha on open)
                                try:
                                    if is_captcha(new_page):
                                        log(tier, "captcha on new page, solving")
                                        if solve_2captcha_captcha(new_page):
                                            log(tier, "captcha solved on new page")
                                        else:
                                            log(tier, "captcha solve failed on new page")
                                except Exception:
                                    pass
                                
                                log(tier, "scrolling 13-25 seconds")
                                
                                # 13 se 25 second tak random scrolling
                                scroll_duration = random.uniform(13, 25)
                                scroll_end = time.time() + scroll_duration
                                while time.time() < scroll_end:
                                    try:
                                        human_scroll(new_page)
                                    except Exception:
                                        pass
                                    time.sleep(random.uniform(0.5, 1.5))
                                log(tier, "new page scrolling completed")
                        else:
                            log(tier, "no ad found for click")
                    except Exception:
                        pass

                try:
                    human_scroll(page)
                except Exception:
                    pass

            try:
                page.screenshot(path=str(FRAMES / "final.png"), timeout=5000)
            except Exception:
                pass
            log(tier, "completed")

        video = page.video
        context.close()
        browser.close()
        log(tier, "browser closed")

        if video:
            try:
                video.save_as(str(MEDIA / f"{job_id}.webm"))
            except Exception:
                pass

    save_env(profile, port, country, proxy_ip)
    save_port(port, f"{PROXY_USER};country={country.upper()};refreshMinutes=9")


def main():
    log(TIER, "session initialized")

    for i in range(TASK_COUNT):
        country = pick_country(REGION_MODE, COUNTRIES_LIST)
        device = pick_device(DEVICE_MODE)
        brand = os.environ.get("DEVICE_BRAND", None)  # Optional brand preference
        run_job(f"job-{i + 1}", TIER, country, device, CLICK_TARGET, task_index=i, brand=brand)
        human_sleep(2, 8)

    log(TIER, "session ended")


if __name__ == "__main__":
    main()