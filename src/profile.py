import random
from data import DEVICES, BROWSERS, REGIONS, lang_for, tz_for, ANDROID_MODELS, IOS_MODELS, make_ua, BRAND_SELECT

# Screen resolutions - Mobile (20 sizes) + Desktop (15 sizes), no tablet
MOBILE_SIZES = [
    (360, 800), (360, 780), (360, 740), (360, 720),
    (375, 812), (375, 667), (375, 800),
    (390, 844), (393, 873), (393, 852),
    (412, 915), (412, 892), (412, 869),
    (414, 896), (414, 736), (414, 789),
    (428, 926),
]
DESKTOP_SIZES = [
    (1920, 1080), (1366, 768), (1600, 900), (1440, 900),
    (1280, 720), (1536, 864), (1680, 1050), (1920, 1200),
    (2560, 1440), (1400, 900), (1280, 800),
    (1280, 1024), (1024, 768), (800, 600),
]

def pick_device(mode, ios_count=0, android_count=0, desktop_count=0):
    """Pick device based on mode or manual counts"""
    if mode in ("iphone", "ios"):  # workflow "iphone" -> code "ios"
        mode = "ios"
    if mode in DEVICES:
        return mode
    if mode == "manual":
        # Return devices based on counts
        devices = []
        devices.extend(["ios"] * ios_count)
        devices.extend(["android"] * android_count)
        devices.extend(["desktop"] * desktop_count)
        if devices:
            return random.choice(devices)
    if mode == "random":
        # Desktop priority: 70% desktop, 20% android, 10% iphone
        devices = ["desktop"] * 7 + ["android"] * 2 + ["ios"] * 1
        return random.choice(devices)
    return random.choice(list(DEVICES.keys()))

def pick_browser(device):
    """Pick browser for device"""
    browsers = BROWSERS.get(device, ["chrome"])
    return random.choice(browsers)

def pick_country(mode, countries=None):
    """Pick country based on mode: fixed, list, or random"""
    all_countries = list(REGIONS.keys())
    if mode == "fixed":
        # Single country from countries list
        if countries and countries[0] in REGIONS:
            return countries[0]
        return random.choice(all_countries)
    if mode == "list" and countries:
        # Filter valid countries, then random choice
        valid_countries = [c for c in countries if c in REGIONS]
        if valid_countries:
            return random.choice(valid_countries)
    # Default: random from all
    return random.choice(all_countries)

def pick_model(device, brand=None):
    """Pick a device model for the given device and brand"""
    if device == "android":
        brands = BRAND_SELECT.get("android", list(ANDROID_MODELS.keys()))
        if brand and brand.lower() in ANDROID_MODELS:
            brand_key = brand.lower()
        else:
            brand_key = random.choice(brands)
        models = ANDROID_MODELS.get(brand_key, ["Pixel 8"])
        model_name = random.choice(models)
        return {"brand": brand_key, "name": model_name}
    
    if device == "ios":
        models = IOS_MODELS.get("apple", ["iPhone 15 Pro"])
        model_name = random.choice(models)
        return {"brand": "apple", "name": f"iPhone {model_name}"}
    
    # Desktop - no model needed
    return None

def screen_size(device):
    """Pick random screen size for device"""
    if device in ("android", "ios"):
        return random.choice(MOBILE_SIZES)
    return random.choice(DESKTOP_SIZES)

def build_profile(device, country, tier, brand=None):
    """Build complete browser profile with dynamic UA and model"""
    dev = DEVICES[device]
    browser = pick_browser(device)
    lang = lang_for(country)
    tz = tz_for(country)
    w, h = screen_size(device)
    
    # Pick model and build UA
    model = pick_model(device, brand)
    ua = make_ua(device, browser, model)
    
    return {
        "device": device,
        "browser": browser,
        "model": model,
        "ua": ua,
        "viewport": dev["viewport"],
        "touch": dev["touch"],
        "dpr": dev["dpr"],
        "platform": dev["platform"],
        "lang": lang,
        "tz": tz,
        "screen": {"width": w, "height": h},
        "country": country,
        "tier": tier,
    }