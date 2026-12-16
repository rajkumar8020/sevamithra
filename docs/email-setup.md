# Gmail SMTP Email Setup — SevaMitra AI

SevaMitra AI uses standard SMTP (`smtplib`) to send administrator password reset links. In local development (`APP_ENV=development`), if `SMTP_HOST` is not set, reset links are printed to the backend console instead.

## Using Gmail SMTP (App Password Required)
Google rejects normal Gmail account passwords for SMTP. You must create an **App Password**:

1. Turn on **2-Step Verification** on the sending Google account.
2. Go to **Google Account → Security → 2-Step Verification → App passwords**.
3. Create a new app password named **SevaMitra** and copy the 16-character code.
4. Put the values in `backend/.env` (or root `.env`; never commit `.env` to git):
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=your.sending.address@gmail.com
   SMTP_PASSWORD=<16-character app password>
   MAIL_FROM=SevaMitra AI <your.sending.address@gmail.com>
   FRONTEND_URL=http://127.0.0.1:5173
   RESET_REVEAL_EMAIL_MATCH=true
   ```
   *(Set `RESET_REVEAL_EMAIL_MATCH=false` in production so password reset does not reveal whether an email belongs to an admin.)*
5. Restart the backend server (settings are read at startup).

## Testing Email Delivery from the CLI
From `backend/`, run:
```powershell
.\.venv\Scripts\python.exe -m app.scripts.send_test_email you@example.com
```
It will report either success or the exact SMTP error (for example authentication failure or port blockage).
