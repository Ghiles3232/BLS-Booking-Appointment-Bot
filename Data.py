# Data.py - Configuration for BLS Algeria appointment booking

CONTACT_PHONE = "+201286016083"

# Algeria BLS Spain Visa - Official booking portal
BASE_URL = "https://algeria.blsspainglobal.com"
LOGIN_URL = "https://algeria.blsspainglobal.com/DZA/account/login"
BOOK_APPOINTMENT_URL = "https://algeria.blsspainglobal.com/DZA/account/book-appointment"

# Credentials - set via environment variables (BLS_EMAIL, BLS_PASSWORD) or .env
# Never commit credentials to git

# Polling interval in seconds when checking for slots
CHECK_INTERVAL_SECONDS = 60

# Browser: "chromium", "firefox", or "webkit"
BROWSER_TYPE = "chromium"

# Run browser in headed mode (visible) for debugging, False for background
HEADED = True

# Timeout for page loads (ms)
PAGE_TIMEOUT = 30000

# Local demo filenames (fallback)
SAMPLE_SLOTS_FILE = "slots.json"
BOOKINGS_FILE = "bookings.json"
