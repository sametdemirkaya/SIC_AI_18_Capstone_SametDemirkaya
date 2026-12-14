"""Proje sabitleri (TRD §1)."""

SEED = 42  # K-24

WINDOW_HOURS = 24  # kayan pencere uzunluğu
MAX_ANCHORS_PER_USER = 168  # eğitimde kullanıcı başına en fazla saatlik çapa (K-36)

THRESHOLD_DEFAULT = 70  # risk eşiği, % (K-06)
THRESHOLD_MIN = 50
THRESHOLD_MAX = 95

WHATIF_HORIZON_MIN = 240  # What-If ufku, dk (K-40)
WHATIF_STEP_MIN = 5

# Ham zaman damgaları UTC; en düşük kullanım 09:00 → yerel 04:00 olacak şekilde UTC−5 (K-35, EDA §a)
TZ_OFFSET_HOURS = -5

# 87 uygulamanın kategorisi (TRD §2 adım 6, EDA §b). Listede olmayan uygulama yoktur (test: 87/87).
_SOCIAL_VIDEO = [
    "Facebook", "Instagram", "YouTube", "Twitter", "Snapchat", "Reddit", "Pinterest", "Netflix",
    "Hulu", "Quora", "Badoo", "Flickr", "Movie Play Box", "Swagbucks Watch (TV)", "EntertaiNow",
]
_MESSAGING = [
    "Facebook Messenger", "Messenger Lite", "Messages", "Messaging", "Verizon Messages",
    "WhatsApp Messenger", "Telegram", "Telegram X", "Hangouts", "Kik", "WeChat", "imo", "Discord",
    "TextNow", "Text One", "Phone", "Android In Call UI",
    "Gmail", "Samsung Email", "Yahoo Mail", "Microsoft Outlook", "AOL",
]
_BROWSER = ["Google Chrome", "Samsung Internet Browser", "Brave Browser", "Google", "Microsoft Bing Search"]
_OTHER = [
    "Amazon Shopping", "Army Men Strike", "Baseball Boy!", "Calculator", "Calendar", "Calorie Counter",
    "Camera", "Clean Master", "Clock", "Contacts", "DigiHUD Pro Speedometer", "Faceu",
    "Flipboard Briefing", "Google Drive", "Google Photos", "Google Play Music", "Google Play Store",
    "Ibotta", "Lucktastic", "MAX Cleaner", "MUIQ Survey App", "Maps", "MetroZone",
    "Minesweeper Classic (Mines)", "OfferUp", "Pandora Music", "PayPal Mobile Cash", "Pixlr",
    "Podcast Addict", "Receipt Hog", "Reward Stash", "Robinhood", "Samsung Gallery", "Samsung Notes",
    "Samsung Pay", "Settings", "Slidejoy", "Spotify Music", "SurveyCow", "Swagbucks", "S’more",
    "The PCH App", "Walmart", "Words With Friends 2", "eBay",
]
APP_CATEGORY = {
    **dict.fromkeys(_SOCIAL_VIDEO, "social_video"),
    **dict.fromkeys(_MESSAGING, "messaging"),
    **dict.fromkeys(_BROWSER, "browser"),
    **dict.fromkeys(_OTHER, "other"),
}

# Sandbox'taki 6 uygulama: API adı → LSApp adı (INTENT 5, K-08)
SANDBOX_APPS = {
    "YouTube": "YouTube",
    "Instagram": "Instagram",
    "Facebook": "Facebook",
    "Twitter": "Twitter",
    "WhatsApp": "WhatsApp Messenger",
    "Chrome": "Google Chrome",
}
BAND_OFFSET = 20  # renk bandı: düşük < eşik − 20 ≤ orta < eşik ≤ yüksek (K-14)
