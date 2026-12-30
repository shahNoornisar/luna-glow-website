# Luna Glow Studio — working salon website starter

This is a fictional salon demo, not the official site of a real salon. Replace the business name, services, prices, contact details, policies and imagery only with information you are authorized to use.

## What works
- Flask website with responsive service and booking pages.
- Appointment requests are validated and saved to a local SQLite database (`salon.db`).
- Password-protected admin page at `/admin` lists requests.
- Chat endpoint uses OpenAI Responses API when `OPENAI_API_KEY` is configured. Without a key it returns a clearly-labelled fallback response.

## Run locally (Windows)
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create a virtual environment (optional but recommended): `py -m venv .venv` then `.venv\\Scripts\\activate`.
4. Install packages: `py -m pip install -r requirements.txt`.
5. Copy `.env.example` to `.env`.
6. Set a long random `FLASK_SECRET_KEY` and a strong `ADMIN_PASSWORD` in `.env`.
7. For real AI chat, add an OpenAI API key to `OPENAI_API_KEY`. API usage is billed separately from ChatGPT; check API billing before use. Never put the key in HTML or JavaScript.
8. Start: `py app.py`.
9. Visit `http://127.0.0.1:5000` and admin at `http://127.0.0.1:5000/admin`.

## Before production
- Get the real salon owner's written approval and accurate business details.
- Configure HTTPS, secure secrets, backups, rate limiting, CSRF protection, privacy notice and retention policy.
- Use a production WSGI server (e.g. Waitress) and a persistent database/storage service. The local SQLite database is suitable for a demo/small local test, not a robust multi-instance deployment.
- Configure transactional email/SMS notifications and test them; this starter does not send booking emails or confirm availability automatically.
- Set actual opening hours, appointment capacity, timezone, cancellation policy and service prices. Current booking form stores requests; it does not check calendar availability or confirm bookings.
- Review local privacy, consumer and accessibility requirements before launch.
