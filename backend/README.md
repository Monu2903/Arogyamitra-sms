ArogyaMitra — backend (Twilio SMS)
=================================

This folder contains a minimal Flask backend that handles incoming SMS via Twilio, a simple conversational SMS flow, and an outbound SMS queue for offline retries.

Quick start (Windows PowerShell)
1. Create a virtual environment and install dependencies:

```powershell
cd C:\Users\Neha\Downloads\ArogyaMitra\backend
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy `.env` and fill credentials (do NOT commit real secrets):

```powershell
copy .env .env.local
# edit .env.local and set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
```

3. Run the server using the helper script:

```powershell
.\run_backend.ps1
```

Or run manually:

```powershell
Set-Item -Path Env:FLASK_APP -Value app.py
Set-Item -Path Env:FLASK_ENV -Value development
Set-Item -Path Env:TWILIO_ACCOUNT_SID -Value <your_sid>
Set-Item -Path Env:TWILIO_AUTH_TOKEN -Value <your_token>
python -m flask run --port 5000
```

Expose locally for Twilio testing with ngrok:

```bash
ngrok http 5000
# set Twilio webhook (Messaging → A MESSAGE COMES IN) to https://<ngrok-id>.ngrok.io/webhook/sms
```

APIs
- `POST /webhook/sms` — Twilio incoming SMS webhook (TwiML response)
- `POST /api/sms/receive` — simulate inbox (JSON or form)
- `POST /api/sms/send` — send outbound SMS (returns `sent` or `queued`)
- `POST /api/sms/enqueue` — enqueue outbound for later
- `GET  /api/sms/queue` — view outbound queue
- `GET  /api/profiles` — view saved profiles

Notes
- Twilio trial accounts only send to verified numbers.
- If `VALIDATE_TWILIO_SIG` is `true`, ensure the Twilio auth token matches `TWILIO_AUTH_TOKEN`.
