# BLS Algeria Appointment Booking Bot

Automated appointment booking for **Algeria BLS Spain Visa** at [algeria.blsspainglobal.com](https://algeria.blsspainglobal.com/DZA/account/login).

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Set your credentials** (choose one):
   - Create a `.env` file (copy from `.env.example`):
     ```
     BLS_EMAIL=your_email@example.com
     BLS_PASSWORD=your_password
     ```
   - Or set environment variables:
     ```powershell
     $env:BLS_EMAIL="your_email@example.com"
     $env:BLS_PASSWORD="your_password"
     ```

## Usage

**Run the automation** (logs in and monitors for available slots):
```bash
python Main.py
```
Then choose option 1 for the real BLS site.

**Or run the automation directly:**
```bash
python bls_automation.py
```

**Run the local demo** (no website, simulated slots):
```bash
python Main.py --demo
```

## How it works

1. Opens a browser and logs into your BLS Algeria account
2. Navigates to the book-appointment section
3. Checks every 60 seconds for available slots
4. When slots appear, alerts you to complete the booking in the browser

## Configuration

Edit `Data.py` to change:
- `CHECK_INTERVAL_SECONDS` – how often to check for slots (default: 60)
- `HEADED` – `True` to see the browser, `False` for background
- `PAGE_TIMEOUT` – page load timeout in ms
