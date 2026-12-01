#!/usr/bin/env python3
"""Tiny form-to-email service for the Sparq demo. Python standard library only.

POST /api/audit with JSON {first, last, company, email, issues, website}
and it emails the request to MAIL_TO through the SMTP server in the env vars.
Returns 503 {"error": "not_configured"} when SMTP_HOST is unset, so the
browser can fall back to opening the visitor's mail app instead.
"""
import json, os, re, smtplib, ssl, time
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAIL_TO = os.environ.get("MAIL_TO", "ldubois@sparqaz.com")
SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
SMTP_SECURITY = os.environ.get("SMTP_SECURITY", "starttls").lower()  # starttls | ssl | none
MAIL_FROM = os.environ.get("MAIL_FROM", SMTP_USER or MAIL_TO)
SUBJECT_PREFIX = os.environ.get("SUBJECT_PREFIX", "Free IT Audit request")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
LIMITS = {"first": 80, "last": 80, "company": 120, "email": 200, "issues": 5000}
RATE = {}  # ip -> [timestamps]
RATE_MAX, RATE_WINDOW = 5, 3600


def clean(v, n):
    # strip control chars (blocks header injection), trim, cap length
    v = str(v or "")
    if n == LIMITS["issues"]:  # multi-line field: keep \n, drop other controls
        v = re.sub(r"[\x00-\x09\x0b-\x1f\x7f]", "", v.replace("\r\n", "\n"))
    else:  # single-line field: no CR/LF or other controls
        v = re.sub(r"[\x00-\x1f\x7f]+", " ", v)
    return v.strip()[:n]


def rate_ok(ip):
    now = time.time()
    hits = [t for t in RATE.get(ip, []) if now - t < RATE_WINDOW]
    if len(hits) >= RATE_MAX:
        RATE[ip] = hits
        return False
    RATE[ip] = hits + [now]
    return True


def send(d):
    name = f"{d['first']} {d['last']}".strip()
    msg = EmailMessage()
    msg["Subject"] = f"{SUBJECT_PREFIX}: {name}" + (f" ({d['company']})" if d["company"] else "")
    msg["From"] = formataddr(("Sparq Website", MAIL_FROM))
    msg["To"] = MAIL_TO
    msg["Reply-To"] = formataddr((name, d["email"]))
    msg["Message-ID"] = make_msgid(domain=MAIL_FROM.split("@")[-1])
    msg.set_content(
        "New Free IT Audit request from the website.\n\n"
        f"Name:     {name}\n"
        f"Company:  {d['company'] or '-'}\n"
        f"Email:    {d['email']}\n\n"
        f"Issues / Concerns:\n{d['issues'] or '-'}\n\n"
        "Reply to this email to answer them directly.\n"
    )
    ctx = ssl.create_default_context()
    if SMTP_SECURITY == "ssl":
        s = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx, timeout=20)
    else:
        s = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20)
        if SMTP_SECURITY == "starttls":
            s.starttls(context=ctx)
    with s:
        if SMTP_USER:
            s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)


class H(BaseHTTPRequestHandler):
    server_version = "sparq-mailer"

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            return self.reply(200, {"ok": True, "configured": bool(SMTP_HOST)})
        self.reply(404, {"error": "not_found"})

    def do_POST(self):
        if self.path != "/api/audit":
            return self.reply(404, {"error": "not_found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n > 20000:
                return self.reply(413, {"error": "too_large"})
            raw = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self.reply(400, {"error": "bad_json"})
        if raw.get("website"):  # honeypot field, humans never fill it
            return self.reply(200, {"ok": True})
        d = {k: clean(raw.get(k), lim) for k, lim in LIMITS.items()}
        if not d["first"] or not EMAIL_RE.match(d["email"]):
            return self.reply(422, {"error": "invalid"})
        ip = self.headers.get("X-Real-IP") or self.client_address[0]
        if not rate_ok(ip):
            return self.reply(429, {"error": "rate_limited"})
        if not SMTP_HOST:
            return self.reply(503, {"error": "not_configured"})
        try:
            send(d)
        except Exception as e:
            print("send failed:", type(e).__name__, e, flush=True)
            return self.reply(502, {"error": "send_failed"})
        print(f"sent audit request from {d['email']} to {MAIL_TO}", flush=True)
        self.reply(200, {"ok": True})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print(f"mailer on :8000, MAIL_TO={MAIL_TO}, smtp={'on' if SMTP_HOST else 'OFF (mailto fallback)'}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
