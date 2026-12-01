# Sparq Technologies - Responsive Site Demo

Created 2026-11-30. A mobile-friendly rebuild of www.sparqaz.com: same content, same black / white / electric-blue look. Two containers: nginx for the site, and a small Python service that emails the audit form to Lane Dubois.

## Run it

```
docker compose up -d --build
```

Open http://localhost:8080 (change the left side of `8080:80` in docker-compose.yml to use another port).

Out of the box the form works without any email setup: when the mail service is not configured, Submit opens the visitor's own email app with the request already written and addressed to Lane.

## Deploy on Portainer (app-twingeckos.com)

Portainer pulls this repo and builds both images itself. The site listens on port 8087, bound to the Docker bridge (172.17.0.1), because 8080 is already used on that server. Nginx Proxy Manager can reach it there, but the port is not open to the internet. DNS needs no change: *.app-twingeckos.com already points at the server.

1. **Make a GitHub token Portainer can use.** In GitHub, go to Settings, Developer settings, Fine-grained tokens. Create one limited to the `sparq` repo with Contents: Read-only.
2. **Create the stack.** In Portainer go to Stacks, then Add stack, then Repository:
   - Name: `sparq-demo`
   - Repository URL: `https://github.com/jedaustin/sparq`
   - Repository reference: `refs/heads/main`
   - Compose path: `portainer-stack.yml`
   - Authentication: on, username `jedaustin`, password = the token
   - Optional: turn on GitOps updates (polling, every 5 minutes) so a push to main redeploys automatically
   - Environment variables: add the mail settings here when you have them (see below). Nothing is required to start.
   - Deploy the stack.
3. **Add the proxy host.** In Nginx Proxy Manager, add a Proxy Host:
   - Domain: `sparq.app-twingeckos.com`
   - Scheme `http`, Forward Hostname `172.17.0.1`, Port `8087`
   - SSL tab: request a Let's Encrypt certificate, turn on Force SSL and HTTP/2
4. Open https://sparq.app-twingeckos.com

To update the site: change the files, push to main. With GitOps updates on, Portainer redeploys by itself; otherwise open the stack and click "Pull and redeploy".

## Make the form send email directly

1. Plain Docker: copy `.env.example` to `.env` next to docker-compose.yml. Portainer: enter the same names and values in the stack's Environment variables panel and click Update the stack.
2. Fill in an SMTP account. Their mail is on Google Workspace, so the simplest is a Workspace mailbox (for example website@sparqaz.com) with an App Password: `SMTP_HOST=smtp.gmail.com`, port 587, `SMTP_SECURITY=starttls`.
3. `docker compose up -d` again. `curl localhost:8080/api/health` should show `"configured": true`.

Each request arrives as a plain-text email with the visitor set as Reply-To, so Lane can just hit Reply.

Built-in protection: a hidden honeypot field for bots, 5 submissions per hour per IP, input length caps, and stripping of line breaks from single-line fields so nobody can inject extra mail headers.

## Recipient address

Audit requests go to `ldubois@sparqaz.com`. To change it, set `MAIL_TO=` in `.env` and also update `MAIL_TO` near the top of the form section in `site/js/main.js` (used for the email-app fallback).

## Contact details on the site

Lane Dubois and 520.450.1643 appear on the contact page, in the footer, in every call-to-action band, in the desktop header, and as a call button in the phone header. All are tap-to-call links. To change them, edit `PHONE_DISPLAY`, `PHONE_TEL` and `CONTACT_NAME` at the top of `build.py`, run `python3 build.py`, and rebuild.

## What is in here

| Path | Purpose |
|---|---|
| `site/` | The static site (6 pages, one CSS file, one small JS file, images) |
| `nginx.conf` | Serves the site, sends `/api/` to the mailer, and 301-redirects the old Wix URLs (`/contactus`, `/services-2`, `/why-sparq`, `/clients`, `/about-3`) to the new pages |
| `Dockerfile` | nginx:1.27-alpine web container |
| `mailer/` | Form-to-email service (Python standard library only, runs as an unprivileged user) |
| `docker-compose.yml`, `.env.example` | Runs both containers with plain Docker; mail settings come from `.env` |
| `portainer-stack.yml` | Stack file Portainer builds from this repo (see "Deploy on Portainer") |
| `build.py` | Generates the HTML pages from the content in the script. Edit copy there, run `python3 build.py`, rebuild |

## Notes

- Fonts load from Google Fonts, so the demo machine needs internet access for the exact typefaces (it falls back to system fonts otherwise).
- The "Sparq IT Team vs Internal IT Team" comparison was a picture on the original. It is now real text, readable on phones and by screen readers. Two typos from the image ("Immedtate", "includied") are corrected.
- Long dashes in the original copy were replaced with plain punctuation.
- Automated accessibility scan (axe-core, WCAG 2.2 AA plus best practices): zero violations on all six pages, and no page is wider than a phone screen at 390px.
