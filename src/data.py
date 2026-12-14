import os
import random

# Country codes with language + timezone
# Source: ProxyRack live API - all supported countries
# Excluded: Israel (IL) + 17 low-IP countries (ER, FM, FO, GG, GL, KM, MH, TL, TM, TV, VU, DM, SB, PG, SD, TD, CF)
REGIONS = {
    # Africa (46)
    "dz": ("ar-DZ", "Africa/Algiers"),
    "ao": ("pt-AO", "Africa/Luanda"),
    "bw": ("en-BW", "Africa/Gaborone"),
    "bi": ("fr-BI", "Africa/Bujumbura"),
    "cm": ("fr-CM", "Africa/Douala"),
    "ci": ("fr-CI", "Africa/Abidjan"),
    "cd": ("fr-CD", "Africa/Kinshasa"),
    "cg": ("fr-CG", "Africa/Brazzaville"),
    "dj": ("fr-DJ", "Africa/Djibouti"),
    "gq": ("es-GQ", "Africa/Malabo"),
    "et": ("am-ET", "Africa/Addis_Ababa"),
    "ga": ("fr-GA", "Africa/Libreville"),
    "gh": ("en-GH", "Africa/Accra"),
    "gm": ("en-GM", "Africa/Banjul"),
    "gn": ("fr-GN", "Africa/Conakry"),
    "ke": ("en-KE", "Africa/Nairobi"),
    "lr": ("en-LR", "Africa/Monrovia"),
    "ls": ("en-LS", "Africa/Maseru"),
    "ly": ("ar-LY", "Africa/Tripoli"),
    "mg": ("fr-MG", "Indian/Antananarivo"),
    "ml": ("fr-ML", "Africa/Bamako"),
    "mr": ("ar-MR", "Africa/Nouakchott"),
    "mu": ("en-MU", "Indian/Mauritius"),
    "ma": ("ar-MA", "Africa/Casablanca"),
    "mz": ("pt-MZ", "Africa/Maputo"),
    "na": ("en-NA", "Africa/Windhoek"),
    "ne": ("fr-NE", "Africa/Niamey"),
    "ng": ("en-NG", "Africa/Lagos"),
    "rw": ("rw-RW", "Africa/Kigali"),
    "re": ("fr-Re", "Indian/Reunion"),
    "st": ("pt-ST", "Africa/Sao_Tome"),
    "sn": ("fr-SN", "Africa/Dakar"),
    "sc": ("fr-SC", "Indian/Mahe"),
    "sl": ("en-SL", "Africa/Freetown"),
    "so": ("so-SO", "Africa/Mogadishu"),
    "za": ("en-ZA", "Africa/Johannesburg"),
    "ss": ("en-SS", "Africa/Juba"),
    "sz": ("en-SZ", "Africa/Mbabane"),
    "tz": ("sw-TZ", "Africa/Dar_es_Salaam"),
    "tg": ("fr-TG", "Africa/Lome"),
    "tn": ("ar-TN", "Africa/Tunis"),
    "zm": ("en-ZM", "Africa/Lusaka"),
    "zw": ("sn-ZW", "Africa/Harare"),
    "cv": ("pt-CV", "Atlantic/Cape_Verde"),
    "bj": ("fr-BJ", "Africa/Porto-Novo"),
    "bf": ("fr-BF", "Africa/Ouagadougou"),
    # Americas (47)
    "ai": ("en-AI", "America/Anguilla"),
    "ag": ("en-AG", "America/Antigua"),
    "ar": ("es-AR", "America/Argentina/Buenos_Aires"),
    "aw": ("nl-AW", "America/Aruba"),
    "bb": ("en-BB", "America/Barbados"),
    "bo": ("es-BO", "America/La_Paz"),
    "br": ("pt-BR", "America/Sao_Paulo"),
    "bz": ("en-BZ", "America/Belize"),
    "ca": ("en-CA", "America/Toronto"),
    "ky": ("en-KY", "America/Cayman"),
    "cl": ("es-CL", "America/Santiago"),
    "co": ("es-CO", "America/Bogota"),
    "cr": ("es-CR", "America/Costa_Rica"),
    "cu": ("es-CU", "America/Havana"),
    "cw": ("pap-CW", "America/Curacao"),
    "do": ("es-DO", "America/Santo_Domingo"),
    "ec": ("es-EC", "America/Guayaquil"),
    "sv": ("es-SV", "America/El_Salvador"),
    "gd": ("en-GD", "America/Grenada"),
    "gl": ("kl-GL", "America/Nuuk"),
    "gp": ("fr-GP", "America/Guadeloupe"),
    "gt": ("es-GT", "America/Guatemala"),
    "gy": ("en-GY", "America/Guyana"),
    "ht": ("fr-HT", "America/Port-au-Prince"),
    "hn": ("es-HN", "America/Tegucigalpa"),
    "jm": ("en-JM", "America/Jamaica"),
    "mq": ("fr-MQ", "America/Martinique"),
    "ms": ("en-MS", "America/Montserrat"),
    "mx": ("es-MX", "America/Mexico_City"),
    "ni": ("es-NI", "America/Managua"),
    "pa": ("es-PA", "America/Panama"),
    "py": ("es-PY", "America/Asuncion"),
    "pe": ("es-PE", "America/Lima"),
    "pr": ("es-PR", "America/Puerto_Rico"),
    "kn": ("en-KN", "America/St_Kitts"),
    "lc": ("en-LC", "America/St_Lucia"),
    "pm": ("fr-PM", "America/Miquelon"),
    "vc": ("en-VC", "America/St_Vincent"),
    "sr": ("nl-SR", "America/Paramaribo"),
    "tt": ("en-TT", "America/Port_of_Spain"),
    "tc": ("en-TC", "America/Grand_Turk"),
    "us": ("en-US", "America/New_York"),
    "uy": ("es-UY", "America/Montevideo"),
    "ve": ("es-VE", "America/Caracas"),
    "vg": ("en-VG", "America/Tortola"),
    "vi": ("en-VI", "America/St_Thomas"),
    # Asia (45, Israel excluded)
    "ae": ("ar-AE", "Asia/Dubai"),
    "af": ("ps-AF", "Asia/Kabul"),
    "am": ("hy-AM", "Asia/Yerevan"),
    "az": ("az-AZ", "Asia/Baku"),
    "bd": ("bn-BD", "Asia/Dhaka"),
    "bh": ("ar-BH", "Asia/Bahrain"),
    "bn": ("ms-BN", "Asia/Brunei"),
    "bt": ("dz-BT", "Asia/Thimphu"),
    "cn": ("zh-CN", "Asia/Shanghai"),
    "ge": ("ka-GE", "Asia/Tbilisi"),
    "hk": ("zh-HK", "Asia/Hong_Kong"),
    "id": ("id-ID", "Asia/Jakarta"),
    "in": ("hi-IN", "Asia/Kolkata"),
    "iq": ("ar-IQ", "Asia/Baghdad"),
    "ir": ("fa-IR", "Asia/Tehran"),
    "jo": ("ar-JO", "Asia/Amman"),
    "kg": ("ky-KG", "Asia/Bishkek"),
    "kh": ("km-KH", "Asia/Phnom_Penh"),
    "kr": ("ko-KR", "Asia/Seoul"),
    "kz": ("kk-KZ", "Asia/Almaty"),
    "la": ("lo-LA", "Asia/Vientiane"),
    "lb": ("ar-LB", "Asia/Beirut"),
    "lk": ("si-LK", "Asia/Colombo"),
    "mm": ("my-MM", "Asia/Yangon"),
    "mn": ("mn-MN", "Asia/Ulaanbaatar"),
    "mo": ("zh-MO", "Asia/Macau"),
    "mv": ("dv-MV", "Indian/Maldives"),
    "my": ("ms-MY", "Asia/Kuala_Lumpur"),
    "np": ("ne-NP", "Asia/Kathmandu"),
    "om": ("ar-OM", "Asia/Muscat"),
    "ph": ("en-PH", "Asia/Manila"),
    "pk": ("en-PK", "Asia/Karachi"),
    "ps": ("ar-PS", "Asia/Hebron"),
    "qa": ("ar-QA", "Asia/Qatar"),
    "ru": ("ru-RU", "Europe/Moscow"),
    "sa": ("ar-SA", "Asia/Riyadh"),
    "sg": ("en-SG", "Asia/Singapore"),
    "sy": ("ar-SY", "Asia/Damascus"),
    "th": ("th-TH", "Asia/Bangkok"),
    "tj": ("tg-TJ", "Asia/Dushanbe"),
    "tr": ("tr-TR", "Europe/Istanbul"),
    "tw": ("zh-TW", "Asia/Taipei"),
    "uz": ("uz-UZ", "Asia/Tashkent"),
    "vn": ("vi-VN", "Asia/Ho_Chi_Minh"),
    "ye": ("ar-YE", "Asia/Aden"),
    # Europe (48)
    "ad": ("ca-AD", "Europe/Andorra"),
    "al": ("sq-AL", "Europe/Tirane"),
    "at": ("de-AT", "Europe/Vienna"),
    "ba": ("bs-BA", "Europe/Sarajevo"),
    "be": ("nl-BE", "Europe/Brussels"),
    "bg": ("bg-BG", "Europe/Sofia"),
    "by": ("be-BY", "Europe/Minsk"),
    "ch": ("de-CH", "Europe/Zurich"),
    "cy": ("el-CY", "Asia/Nicosia"),
    "cz": ("cs-CZ", "Europe/Prague"),
    "de": ("de-DE", "Europe/Berlin"),
    "dk": ("da-DK", "Europe/Copenhagen"),
    "ee": ("et-EE", "Europe/Tallinn"),
    "es": ("es-ES", "Europe/Madrid"),
    "fi": ("fi-FI", "Europe/Helsinki"),
    "fr": ("fr-FR", "Europe/Paris"),
    "gb": ("en-GB", "Europe/London"),
    "gi": ("en-GI", "Europe/Gibraltar"),
    "gr": ("el-GR", "Europe/Athens"),
    "hr": ("hr-HR", "Europe/Zagreb"),
    "hu": ("hu-HU", "Europe/Budapest"),
    "ie": ("en-IE", "Europe/Dublin"),
    "im": ("en-IM", "Europe/Isle_of_Man"),
    "is": ("is-IS", "Atlantic/Reykjavik"),
    "it": ("it-IT", "Europe/Rome"),
    "je": ("en-JE", "Europe/Jersey"),
    "lt": ("lt-LT", "Europe/Vilnius"),
    "lu": ("fr-LU", "Europe/Luxembourg"),
    "lv": ("lv-LV", "Europe/Riga"),
    "mc": ("fr-MC", "Europe/Monaco"),
    "md": ("ro-MD", "Europe/Chisinau"),
    "me": ("sr-ME", "Europe/Podgorica"),
    "mk": ("mk-MK", "Europe/Skopje"),
    "mt": ("mt-MT", "Europe/Malta"),
    "nl": ("nl-NL", "Europe/Amsterdam"),
    "no": ("no-NO", "Europe/Oslo"),
    "pl": ("pl-PL", "Europe/Warsaw"),
    "pt": ("pt-PT", "Europe/Lisbon"),
    "ro": ("ro-RO", "Europe/Bucharest"),
    "rs": ("sr-RS", "Europe/Belgrade"),
    "se": ("sv-SE", "Europe/Stockholm"),
    "si": ("sl-SI", "Europe/Ljubljana"),
    "sk": ("sk-SK", "Europe/Bratislava"),
    "sm": ("it-SM", "Europe/San_Marino"),
    "ua": ("uk-UA", "Europe/Kiev"),
    "xk": ("sq-XK", "Europe/Pristina"),
    # Oceania (10)
    "au": ("en-AU", "Australia/Sydney"),
    "ck": ("en-CK", "Pacific/Rarotonga"),
    "fj": ("en-FJ", "Pacific/Fiji"),
    "gu": ("en-GU", "Pacific/Guam"),
    "ki": ("en-KI", "Pacific/Tarawa"),
    "nc": ("fr-NC", "Pacific/Noumea"),
    "nr": ("na-NR", "Pacific/Nauru"),
    "nz": ("en-NZ", "Pacific/Auckland"),
    "to": ("to-TO", "Pacific/Tongatapu"),
    "pw": ("en-PW", "Pacific/Palau"),
}

# Middle East additional (no Israel - excluded as per requirement)
MIDDLE_EAST = {
    "sa": ("ar-SA", "Asia/Riyadh"),
    "ae": ("ar-AE", "Asia/Dubai"),
    "eg": ("ar-EG", "Africa/Cairo"),
    "qa": ("ar-QA", "Asia/Qatar"),
    "kw": ("ar-KW", "Asia/Kuwait"),
    "bh": ("ar-BH", "Asia/Bahrain"),
    "om": ("ar-OM", "Asia/Muscat"),
    "jo": ("ar-JO", "Asia/Amman"),
    "lb": ("ar-LB", "Asia/Beirut"),
    "sy": ("ar-SY", "Asia/Damascus"),
    "iq": ("ar-IQ", "Asia/Baghdad"),
    "ir": ("fa-IR", "Asia/Tehran"),
    "ye": ("ar-YE", "Asia/Aden"),
    "ps": ("ar-PS", "Asia/Hebron"),
}

DEFAULT_LANG = "en-US"
DEFAULT_TZ = "UTC"

# Device profiles
DEVICES = {
    "android": {
        "ua": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 2.6,
        "platform": "Linux armv81",
    },
    "ios": {
        "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 3,
        "platform": "iPhone",
    },
    "desktop": {
        "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "viewport": {"width": 1366, "height": 768},
        "touch": 0,
        "dpr": 1,
        "platform": "Win32",
    },
}

# Android models by brand (~50 brands)
ANDROID_MODELS = {
    "samsung": ["Galaxy S24 Ultra", "Galaxy S24", "Galaxy S23 Ultra", "Galaxy S23", "Galaxy A54", "Galaxy A34", "Galaxy M54", "Galaxy Fold5", "Galaxy Flip5"],
    "google": ["Pixel 8 Pro", "Pixel 8", "Pixel 7 Pro", "Pixel 7", "Pixel 6a", "Pixel Fold"],
    "oneplus": ["12", "12R", "11", "11R", "Nord 3", "Nord CE 4"],
    "xiaomi": ["14 Ultra", "14", "13 Pro", "13", "Redmi Note 13 Pro", "Redmi Note 12", "Poco X6", "Poco F6"],
    "oppo": ["Find X7", "Find N3", "Reno 11", "A83", "A79"],
    "vivo": ["X100 Pro", "X100", "V40", "V30", "Y36"],
    "realme": ["GT 6", "GT 5 Pro", "12 Pro+", "C67"],
    "motorola": ["Edge 50 Ultra", "Edge 50", "Moto G84", "Razr 50", "Moto G54"],
    "nokia": ["G42", "X30", "C32"],
    "sony": ["Xperia 1 V", "Xperia 5 V", "Xperia 10 V"],
    "lg": ["Velvet", "V50 ThinQ", "Q60"],
    "huawei": ["P60 Pro", "Mate 60", "P30 Pro"],
    "asus": ["ROG Phone 8", "Zenfone 10"],
    "tikone": ["Tikone 2"],
    "tecno": ["Phantom V Fold", "Camon 30"],
    "infinix": ["Zero 30", "Note 40", "GT 20 Pro"],
    "nothing": ["Phone (2)", "Phone (1)"],
    "cmf": ["Phone 1"],
    "zte": ["Blade A72"],
    "alcatel": ["20 series"],
    "micromax": ["IN Note 2"],
    "lava": ["Agle 2"],
    "honor": ["Magic 6", "X50"],
    "iqoo": ["12", "Neo 9 Pro"],
    "poco": ["X6 Pro", "F5"],
    "redmi": ["Note 13", "Note 12"],
    "nothing2": ["Phone (2)"],
    "oneplus_nord": ["Nord N20"],
    "oppo2": ["Reno 10"],
    "vivo2": ["T2"],
    "samsung2": ["Galaxy A15", "Galaxy M14"],
    "xiaomi2": ["Mi 11"],
    "motorola2": ["G73"],
    "nokia2": ["G21"],
    "sony2": ["Xperia 5 IV"],
    "asus2": ["ROG 6"],
    "huawei2": ["Nova 12"],
    "realme2": ["Narzo 60"],
    "oppo3": ["A37"],
    "vivo3": ["Y21"],
    "infinix2": ["Hot 30"],
    "tecno2": ["Pova 6"],
    "lava2": ["Z6"],
    "micromax2": ["Indus"],
    "zte2": ["Axon"],
    "alcatel2": ["902"],
    "tikone2": ["Tikone"],
    "poco2": ["M4"],
}

# iOS models by brand (Apple ke alawa koi nahi, lekin structure brands ke hisaab se)
IOS_MODELS = {
    "apple": [
        # iPhone 16 series (newest)
        "16 Pro Max", "16 Pro", "16", "16 Plus",
        # iPhone 15 series
        "15 Pro Max", "15 Pro", "15", "15 Plus",
        # iPhone 14 series
        "14 Pro Max", "14 Pro", "14", "14 Plus",
        # iPhone 13 series
        "13 Pro Max", "13 Pro", "13", "13 mini",
        # iPhone 12 series
        "12 Pro Max", "12 Pro", "12", "12 mini",
        # iPhone 11 series
        "11 Pro Max", "11 Pro", "11",
        # Older models
        "SE", "XS Max", "XS", "XR", "X"
    ],
}

# Era-appropriate browser versions (updated)
BROWSER_VERSIONS = {
    "chrome": {
        "android": ["120.0.6099.230", "119.0.0.0", "121.0.0.0", "122.0.6261.90", "123.0.6312.86"],
        "ios": ["120.0.6099.119", "119.0.6099.118", "121.0.6167.98"],
        "desktop": ["120.0.0.0", "119.0.0.0", "121.0.0.0", "122.0.0.0", "123.0.0.0"]
    },
    "edge": {
        "android": ["120.0.0.0", "121.0.0.0"],
        "ios": [],
        "desktop": ["120.0.0.0", "119.0.0.0", "121.0.0.0", "122.0.0.0"]
    },
    "firefox": {
        "android": ["121.0", "120.0", "122.0"],
        "ios": ["121.0", "120.0"],
        "desktop": ["121.0", "120.0", "122.0"]
    },
    "opera": {
        "android": ["106.0.5249.126", "107.0.5304.68"],
        "ios": [],
        "desktop": ["106.0.0.0", "107.0.0.0", "108.0.0.0"]
    },
    "safari": {
        "android": [],
        "ios": ["17.2", "17.0", "16.6", "15.6"],
        "desktop": []
    },
}

# iOS version logic based on model
def get_ios_version(model_name):
    """Get appropriate iOS version based on iPhone model"""
    if "16" in model_name:
        return "18_0"  # iOS 18
    elif "15" in model_name or "14" in model_name:
        return "17_0"  # iOS 17
    elif "13" in model_name or "12" in model_name:
        return "16_0"  # iOS 16
    elif "11" in model_name or "XR" in model_name or "XS" in model_name:
        return "15_0"  # iOS 15
    elif "SE" in model_name or "X" in model_name:
        return "14_0"  # iOS 14
    else:
        return "15_0"  # Default

# Android version pool (9-16)
ANDROID_VERSIONS = ["9", "10", "11", "12", "13", "14", "15", "16"]

# Windows version pool (10 and 11 - both report as NT 10.0, but Win11 has different build)
WINDOWS_VERSIONS = ["10.0", "11.0"]  # Win11 also reports as 10.0 in UA, but we keep both for variety

# Android model to OS version mapping (era-appropriate)
# Newer flagships get newer Android versions, budget/older get older versions
ANDROID_MODEL_VERSIONS = {
    # Samsung flagships - latest Android
    "SM-S928U": ["15", "16"],      # Galaxy S24 Ultra
    "SM-S921U": ["15", "16"],      # Galaxy S24
    "SM-S918U": ["14", "15"],      # Galaxy S23 Ultra
    "SM-S911U": ["14", "15"],      # Galaxy S23
    "SM-A546U": ["14", "15"],      # Galaxy A54
    "SM-A346U": ["13", "14"],      # Galaxy A34
    "SM-M546U": ["13", "14"],      # Galaxy M54
    "SM-F946U": ["15", "16"],      # Galaxy Fold5
    "SM-F731U": ["15", "16"],      # Galaxy Flip5
    "SM-A155U": ["13", "14"],      # Galaxy A15
    "SM-M145U": ["12", "13"],      # Galaxy M14
    
    # Google Pixel - latest Android
    "Pixel 8 Pro": ["15", "16"],
    "Pixel 8": ["15", "16"],
    "Pixel 7 Pro": ["14", "15"],
    "Pixel 7": ["14", "15"],
    "Pixel 6a": ["13", "14"],
    "Pixel Fold": ["14", "15"],
    
    # OnePlus - latest Android
    "PHB110": ["15", "16"],        # OnePlus 12
    "PHK110": ["14", "15"],        # OnePlus 11/11R/Nord CE4
    "PHN110": ["14", "15"],        # OnePlus Nord 3/Nord N20
    
    # Xiaomi - latest Android
    "2304FPN6DG": ["15", "16"],    # Xiaomi 14 Ultra / Poco F6
    "23013PK86G": ["15", "16"],    # Xiaomi 14
    "2208123AG": ["14", "15"],     # Xiaomi 13 Pro
    "2201123G": ["14", "15"],      # Xiaomi 13
    "23104PC81A": ["14", "15"],    # Redmi Note 13 Pro
    "2209116AG": ["13", "14"],     # Redmi Note 12
    "23053RN02Y": ["14", "15"],    # Poco X6
    "M2011K1G": ["11", "12"],      # Mi 11
    
    # Oppo
    "PHF110": ["15", "16"],        # Find X7 / Find N3
    "PDHM00": ["13", "14"],        # A83 / A79 / A37
    
    # Vivo
    "V2309A": ["15", "16"],        # X100 Pro / X100
    "V2111A": ["12", "13"],        # V40
    "V2011A": ["11", "12"],        # V30
    "V2227A": ["13", "14"],        # Y36 / T2
    "V2227B": ["12", "13"],        # Y21
    
    # Realme
    "RMX3852": ["15", "16"],       # GT 6 / GT 5 Pro
    "RMX3771": ["14", "15"],       # 12 Pro+ / C67
    "RMX3678": ["13", "14"],       # Narzo 60
    
    # Motorola
    "XT2360-2": ["14", "15"],      # Edge 50 series / Moto G84
    "XT2361-2": ["14", "15"],      # Razr 50 / Moto G54
    "XT2362-2": ["13", "14"],      # G73
    
    # Nokia
    "G42": ["12", "13"],
    "X30": ["13", "14"],
    "C32": ["12", "13"],
    "G21": ["11", "12"],
    
    # Sony
    "Xperia 1 V": ["14", "15"],
    "Xperia 5 V": ["14", "15"],
    "Xperia 10 V": ["13", "14"],
    "Xperia 5 IV": ["13", "14"],
    
    # LG (discontinued, older Android)
    "Velvet": ["11", "12"],
    "V50 ThinQ": ["10", "11"],
    "Q60": ["10", "11"],
    
    # Huawei (no Google services, EMUI)
    "P60 Pro": ["12", "13"],
    "Mate 60": ["13", "14"],
    "P30 Pro": ["10", "11"],
    "Nova 12": ["13", "14"],
    
    # Asus
    "ROG Phone 8": ["15", "16"],
    "Zenfone 10": ["14", "15"],
    "ROG 6": ["13", "14"],
    
    # Honor
    "Magic 6": ["15", "16"],
    "X50": ["12", "13"],
    
    # iQOO
    "iQOO 12": ["15", "16"],
    "Neo 9 Pro": ["14", "15"],
    
    # Poco
    "Poco X6 Pro": ["14", "15"],
    "Poco F5": ["14", "15"],
    "Poco M4": ["12", "13"],
    
    # Redmi
    "Note 13": ["14", "15"],
    "Note 12": ["13", "14"],
    
    # Nothing
    "Phone (2)": ["14", "15"],
    "Phone (1)": ["13", "14"],
    
    # CMF
    "Phone 1": ["14", "15"],
    
    # ZTE
    "Blade A72": ["11", "12"],
    "Axon": ["13", "14"],
    
    # Alcatel
    "20 series": ["11", "12"],
    "902": ["12", "13"],
    
    # Micromax
    "IN Note 2": ["12", "13"],
    "Indus": ["11", "12"],
    
    # Lava
    "Agle 2": ["12", "13"],
    "Z6": ["11", "12"],
    
    # Tecno
    "Phantom V Fold": ["14", "15"],
    "Camon 30": ["14", "15"],
    "Pova 6": ["13", "14"],
    
    # Infinix
    "Zero 30": ["14", "15"],
    "Note 40": ["13", "14"],
    "GT 20 Pro": ["13", "14"],
    "Hot 30": ["12", "13"],
    
    # Tikone
    "Tikone 2": ["12", "13"],
    "Tikone": ["11", "12"],
}

def get_android_version(model_code):
    """Get appropriate Android version based on device model"""
    versions = ANDROID_MODEL_VERSIONS.get(model_code, ["13", "14", "15"])
    return random.choice(versions)

# Android device models mapping (brand -> real device models)
ANDROID_DEVICE_MODELS = {
    "samsung": {
        "Galaxy S24 Ultra": "SM-S928U", "Galaxy S24": "SM-S921U", "Galaxy S23 Ultra": "SM-S918U",
        "Galaxy S23": "SM-S911U", "Galaxy A54": "SM-A546U", "Galaxy A34": "SM-A346U",
        "Galaxy M54": "SM-M546U", "Galaxy Fold5": "SM-F946U", "Galaxy Flip5": "SM-F731U",
        "Galaxy A15": "SM-A155U", "Galaxy M14": "SM-M145U",
    },
    "google": {
        "Pixel 8 Pro": "Pixel 8 Pro", "Pixel 8": "Pixel 8", "Pixel 7 Pro": "Pixel 7 Pro",
        "Pixel 7": "Pixel 7", "Pixel 6a": "Pixel 6a", "Pixel Fold": "Pixel Fold",
    },
    "oneplus": {
        "12": "PHB110", "12R": "PHK110", "11": "PHK110", "11R": "PHK110",
        "Nord 3": "PHN110", "Nord CE 4": "PHK110", "Nord N20": "PHN110",
    },
    "xiaomi": {
        "14 Ultra": "2304FPN6DG", "14": "23013PK86G", "13 Pro": "2208123AG",
        "13": "2201123G", "Redmi Note 13 Pro": "23104PC81A", "Redmi Note 12": "2209116AG",
        "Poco X6": "23053RN02Y", "Poco F6": "2304FPN6DG", "Mi 11": "M2011K1G",
    },
    "oppo": {
        "Find X7": "PHF110", "Find N3": "PHF110", "Reno 11": "PHK110",
        "A83": "PDHM00", "A79": "PDHM00", "Reno 10": "PHK110", "A37": "PDHM00",
    },
    "vivo": {
        "X100 Pro": "V2309A", "X100": "V2309A", "V40": "V2111A",
        "V30": "V2011A", "Y36": "V2227A", "T2": "V2227A", "Y21": "V2227A",
    },
    "realme": {
        "GT 6": "RMX3852", "GT 5 Pro": "RMX3852", "12 Pro+": "RMX3771",
        "C67": "RMX3771", "Narzo 60": "RMX3678",
    },
    "motorola": {
        "Edge 50 Ultra": "XT2360-2", "Edge 50": "XT2360-2", "Moto G84": "XT2360-2",
        "Razr 50": "XT2360-2", "Moto G54": "XT2360-2", "G73": "XT2360-2",
    },
}

def make_ua(device, browser, model=None):
    """Build era-appropriate User-Agent"""
    if device == "android":
        brand = model.get("brand", "generic") if isinstance(model, dict) else "generic"
        model_name = model.get("name", "Pixel 8") if isinstance(model, dict) else "Pixel 8"
        
        # Get real device model if available
        real_model = ANDROID_DEVICE_MODELS.get(brand, {}).get(model_name, model_name)
        
        version = random.choice(BROWSER_VERSIONS.get(browser, {}).get("android", ["120.0.0.0"]))
        android_version = get_android_version(real_model)  # Model ke hisaab se Android version
        
        if browser == "chrome":
            return f"Mozilla/5.0 (Linux; Android {android_version}; {real_model}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Mobile Safari/537.36"
        elif browser == "firefox":
            return f"Mozilla/5.0 (Android {android_version}; Mobile; rv:{version.split('.')[0]}.0) Gecko/{version.split('.')[0]}.0 Firefox/{version.split('.')[0]}.0"
        elif browser == "edge":
            return f"Mozilla/5.0 (Linux; Android {android_version}; {real_model}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Mobile Safari/537.36 Edg/{version} Version/{version.split('.')[0]}.0"
        elif browser == "opera":
            return f"Mozilla/5.0 (Linux; Android {android_version}; {real_model}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Mobile Safari/537.36 OP/{version.split('.')[0]}"
        return f"Mozilla/5.0 (Linux; Android {android_version}; {real_model}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Mobile Safari/537.36"

    if device == "ios":
        model_name = model.get("name", "iPhone 15 Pro") if isinstance(model, dict) else "iPhone 15 Pro"
        
        # Get appropriate iOS version based on model
        os_version = get_ios_version(model_name)
        
        if browser == "safari":
            version = random.choice(BROWSER_VERSIONS["safari"]["ios"])
            webkit_version = "605.1.15" if version.startswith("17") else "604.1"
            return f"Mozilla/5.0 (iPhone; CPU iPhone OS {os_version} like Mac OS X) AppleWebKit/{webkit_version} (KHTML, like Gecko) Version/{version} Mobile/15E148 Safari/{version}"
        elif browser == "chrome":
            version = random.choice(BROWSER_VERSIONS["chrome"]["ios"])
            return f"Mozilla/5.0 (iPhone; CPU iPhone OS {os_version} like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/{version} Mobile/15E148 Safari/604.1"
        return f"Mozilla/5.0 (iPhone; CPU iPhone OS {os_version} like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1"

    # desktop - Windows version differentiation
    version = random.choice(BROWSER_VERSIONS.get(browser, {}).get("desktop", ["120.0.0.0"]))
    windows_version = random.choice(WINDOWS_VERSIONS)  # Windows 10 or 11
    
    if browser == "chrome":
        return f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36"
    elif browser == "edge":
        return f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36 Edg/{version}"
    elif browser == "firefox":
        return f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64; rv:{version.split('.')[0]}.0) Gecko/20100101 Firefox/{version.split('.')[0]}.0"
    elif browser == "opera":
        return f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36 OPR/{version.split('.')[0]}.0"
    return f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36"

# Brand select for random mode
BRAND_SELECT = {
    "android": ["samsung", "google", "oneplus", "xiaomi", "oppo", "vivo", "realme", "motorola"],
    "ios": ["apple"],
}

# Browser per device
BROWSERS = {
    "android": ["chrome", "edge", "firefox", "opera"],
    "ios": ["safari", "chrome"],
    "desktop": ["chrome", "edge", "firefox", "opera"],
}

# Links - environment variables se pick honge (TARGET_URL, TARGET_URL_2, ..., TARGET_URL_10)
ADSTERRA = [
    os.environ.get("TARGET_URL", ""),
    os.environ.get("TARGET_URL_2", ""),
    os.environ.get("TARGET_URL_3", ""),
    os.environ.get("TARGET_URL_4", ""),
    os.environ.get("TARGET_URL_5", ""),
    os.environ.get("TARGET_URL_6", ""),
    os.environ.get("TARGET_URL_7", ""),
    os.environ.get("TARGET_URL_8", ""),
    os.environ.get("TARGET_URL_9", ""),
    os.environ.get("TARGET_URL_10", ""),
]
# Empty links filter kar do
ADSTERRA = [link for link in ADSTERRA if link.strip()]
if not ADSTERRA:  # fallback agar koi link na mile
    ADSTERRA = ["https://asiafilm.org/4/2a808816cbc4bee6e07d8ed2531a6530?utm_source=youtube&utm_medium=video_description"]
BLUESKY = []  # Removed - sirf Adsterra use hoga

# Captcha patterns
CAPTCHA_SELECTORS = [
    "iframe[src*='captcha']", "iframe[src*='turnstile']",
    ".g-recaptcha", ".h-captcha", "[class*='cf-turnstile']",
]
CAPTCHA_TEXT = ["verify you are human", "attention required", "checking your browser", "are you a human"]

def lang_for(code):
    return REGIONS.get(code, MIDDLE_EAST.get(code, (DEFAULT_LANG, DEFAULT_TZ)))[0]

def tz_for(code):
    return REGIONS.get(code, MIDDLE_EAST.get(code, (DEFAULT_LANG, DEFAULT_TZ)))[1]