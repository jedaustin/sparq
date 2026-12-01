#!/usr/bin/env python3
"""Build the static Sparq demo site into ./site from page definitions below."""
import os, datetime, hashlib

OUT = os.path.join(os.path.dirname(__file__), "site")

NAV = [
    ("index.html", "Home"),
    ("contact.html", "Contact"),
    ("services.html", "Services"),
    ("advantage.html", "Sparq Advantage"),
    ("clients.html", "Clients"),
    ("about.html", "About"),
]

# Simple stroke icons (24x24 viewBox)
PHONE_DISPLAY = "520.450.1643"
PHONE_TEL = "tel:+15204501643"
CONTACT_NAME = "Lane Dubois"

ICONS = {
    "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "monitor": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4"/><path d="M6 13l3-3 2 2 4-4 2 2"/>',
    "headset": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19c0 1.5-2 2.5-5 2.5"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><rect x="9" y="11" width="6" height="5" rx="1"/><path d="M10 11V9.5a2 2 0 0 1 4 0V11"/>',
    "shieldcheck": '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "cloud": '<path d="M7 18a4.5 4.5 0 0 1-.6-9 6 6 0 0 1 11.5 1.5A3.8 3.8 0 0 1 17.5 18z"/><path d="M10 15v-4l-1.5 1.5M10 11l1.5 1.5M14 15v-4l-1.5 1.5M14 11l1.5 1.5"/>',
    "team": '<circle cx="12" cy="8" r="3"/><circle cx="5.5" cy="10" r="2.2"/><circle cx="18.5" cy="10" r="2.2"/><path d="M6.5 20a5.5 5.5 0 0 1 11 0M2 19a4 4 0 0 1 4.5-4M22 19a4 4 0 0 0-4.5-4"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    "chart": '<path d="M4 20h16"/><rect x="5" y="13" width="3" height="5"/><rect x="10.5" y="9" width="3" height="9"/><rect x="16" y="5" width="3" height="13"/>',
    "handshake": '<path d="M2 11l4-4 4 2 3-2 4 1 5 4"/><path d="M6 7l-4 4 6 6 2-1 2 2 2-1 2 1 4-5"/><path d="M10 9l-2 3 2 1 3-3"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "school": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/>',
    "medical": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M12 7v10M7 12h10"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M8 7h2M14 7h2M8 11h2M14 11h2M8 15h2M14 15h2M11 21v-3h2v3"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}

def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

def ul(items, cls="checklist"):
    return f'<ul class="{cls}">' + "".join(f"<li>{icon('check','li-ico')}<span>{i}</span></li>" for i in items) + "</ul>"

def ver(rel):
    # short content hash so browsers fetch a new copy whenever the file changes
    with open(os.path.join(OUT, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]

def page(fname, title, desc, body):
    links = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a></li>' for h, t in NAV
    )
    year = datetime.date.today().year
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>document.documentElement.className += " js";</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | SPARQ Technologies | Managed IT</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" href="img/mark.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Space+Grotesk:wght@400;500;600&family=Libre+Baskerville&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css?v={ver('css/styles.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="index.html" aria-label="Sparq Technologies home">
      <img src="img/mark.png" alt="" width="44" height="50">
      <span class="brand-text"><span class="brand-name">SPARQ TECHNOLOGIES</span><span class="brand-sub">Managed IT Services</span></span>
    </a>
    <a class="call-btn" href="{PHONE_TEL}" aria-label="Call Sparq at {PHONE_DISPLAY}">{icon('phone')}</a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
      <span></span><span></span><span></span>
    </button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <ul>{links}</ul>
      <a class="nav-phone" href="{PHONE_TEL}">{icon('phone','btn-ico')}<span>{PHONE_DISPLAY}</span></a>
      <a class="btn btn-outline nav-cta" href="contact.html">Get a Free IT Audit {icon('arrow','btn-ico')}</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-brand">
      <img src="img/mark.png" alt="" width="36" height="41">
      <div><strong>SPARQ TECHNOLOGIES</strong><br><span>Managed IT Services - Phoenix, Arizona</span><br><a class="footer-phone" href="{PHONE_TEL}">{PHONE_DISPLAY}</a></div>
    </div>
    <ul class="footer-nav">{links}</ul>
    <p class="footer-copy">&copy; {year} Sparq Technologies. All rights reserved.</p>
  </div>
</footer>
<script src="js/main.js?v={ver('js/main.js')}" defer></script>
</body>
</html>
"""
    assert all(ord(c) < 128 for c in html), f"non-ASCII in {fname}"
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(html)

def cta(text="Let's build an IT strategy that fits your business."):
    return f"""<section class="cta-band">
  <div class="wrap cta-inner">
    <h2>{text}</h2>
    <div class="cta-actions">
      <a class="btn btn-solid" href="contact.html">Schedule Your Free IT Audit {icon('arrow','btn-ico')}</a>
      <a class="btn btn-outline" href="{PHONE_TEL}">{icon('phone','btn-ico')} Call {PHONE_DISPLAY}</a>
    </div>
  </div>
</section>"""

# ---------------- HOME ----------------
features8 = [
    ("headset", "Proactive Support"), ("shield", "Cybersecurity First"), ("cloud", "Cloud Solutions"),
    ("team", "Expert Team"), ("gear", "Strategic IT Management"), ("chart", "Scalable Solutions"),
    ("handshake", "Local Phoenix Support"), ("monitor", "24/7 Monitoring"),
]
strip = [
    ("pin", "Phoenix Based", "Local experts who understand your needs."),
    ("bolt", "Fast Response", "Quick solutions. Less downtime."),
    ("shieldcheck", "Security Focused", "Protecting your business and your data."),
    ("user", "Real People", "Friendly experts who care."),
]
home = f"""<section class="hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">Managed IT Services - Phoenix, AZ</p>
      <h1>Igniting <span class="glow">IT Excellence</span></h1>
      <div class="rule-glow" aria-hidden="true"></div>
      <p class="lead">At Sparq Technologies, we deliver modern, reliable IT solutions built around the way you work. Our mission is simple: empower your business with technology that enhances your operations, strengthens your security, and never gets in the way of your success.</p>
      <div class="hero-actions">
        <a class="btn btn-solid" href="contact.html">Get a Free IT Audit {icon('arrow','btn-ico')}</a>
        <a class="btn btn-outline" href="services.html">Our Services</a>
      </div>
    </div>
    <div class="hero-mark" aria-hidden="true">
      <div class="ring"><span class="orbit"></span><span class="orbit orbit-2"></span><img src="img/mark.png" alt="" width="290" height="334"></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 class="section-title">What we bring to your business</h2>
    <ul class="feature-grid">
      {''.join(f'<li class="feature"><span class="ico-ring">{icon(i)}</span><span>{t}</span></li>' for i,t in features8)}
    </ul>
  </div>
</section>

<section class="section section-tight">
  <div class="wrap">
    <ul class="strip">
      {''.join(f'<li>{icon(i,"strip-ico")}<div><strong>{t}</strong><span>{d}</span></div></li>' for i,t,d in strip)}
    </ul>
  </div>
</section>
{cta("Not sure where your IT stands today?")}"""

# ---------------- SERVICES ----------------
services = [
    ("monitor", "Managed IT Services", "Proactive, reliable IT support that keeps your business running smoothly.", "We handle everything:",
     ["24/7 monitoring &amp; alerting", "Patch management &amp; updates", "Helpdesk &amp; remote support", "Hardware lifecycle planning", "Vendor management", "Documentation &amp; asset tracking"],
     "Less downtime, fewer surprises, and IT that just works."),
    ("shield", "Cybersecurity Protection", "Security isn't optional.", "Our cybersecurity stack includes:",
     ["Endpoint protection", "Threat detection &amp; response", "MFA &amp; identity management", "Email security &amp; anti-phishing", "Firewall &amp; network hardening", "Security awareness training", "Compliance-aligned policies"],
     "Your business stays protected from modern threats."),
    ("cloud", "Cloud &amp; Email Support", "Modern, secure, and efficient cloud solutions.", "We support:",
     ["Microsoft 365", "Google Workspace", "Cloud migrations", "Cloud backups", "Email troubleshooting", "File sharing &amp; permissions", "Remote work enablement"],
     "Your team works faster, smarter, and from anywhere."),
]
def card(i, t, sub, lbl, items, outcome):
    return f"""<article class="card">
  <span class="ico-ring">{icon(i)}</span>
  <h2>{t}</h2>
  <p class="card-sub">{sub}</p>
  <p class="card-label">{lbl}</p>
  {ul(items)}
  <p class="outcome"><strong>Outcome:</strong> {outcome}</p>
</article>"""

services_body = f"""<section class="page-hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap">
    <p class="eyebrow">Services</p>
    <h1>IT that just works</h1>
    <div class="rule-glow" aria-hidden="true"></div>
  </div>
</section>
<section class="section">
  <div class="wrap card-grid">
    {''.join(card(*s) for s in services)}
  </div>
</section>
<section class="section section-tight">
  <div class="wrap banner">
    <h2>Always on. Always watching. Always ready.</h2>
    <p>We detect issues before they impact your business, and respond fast when they do.</p>
  </div>
</section>
{cta()}"""

# ---------------- ADVANTAGE ----------------
sparq_col = ["Known budgetary item", "Immediate access to expert level support at no additional cost",
             "Certain software subscriptions included at no additional cost", "Guaranteed response times",
             "As your partner, we act as an extension of your business",
             "Partner relationships provide cost savings not available to internal IT"]
internal_col = ["Help desk technician costs $60K-$70K / year plus an employment burden of up to 70%, costing you $90K-$115K / year",
                "You are dependent on the skills of the employee at the costs above",
                "Large/complex projects are not scalable", "Unknown skill-set based on experience"]
audit_areas = ["Security", "Compliance", "Infrastructure", "Devices", "Cloud services", "Backup &amp; continuity"]
adv_body = f"""<section class="page-hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap">
    <p class="eyebrow">Sparq Advantage</p>
    <h1>Your Partner, Not Just a Provider</h1>
    <div class="rule-glow" aria-hidden="true"></div>
    <p class="lead">At Sparq, we don't operate like a ticket mill. We integrate with your workflows, your culture, and your goals. Our mission is simple: deliver IT that feels effortless, secure, and dependable, every day.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 class="section-title script">Experience The Sparq Advantage</h2>
    <div class="compare">
      <div class="compare-col compare-sparq">
        <h3>Sparq IT Team</h3>
        <ul>{''.join(f"<li>{icon('check','li-ico')}<span>{x}</span></li>" for x in sparq_col)}</ul>
      </div>
      <div class="compare-col compare-internal">
        <h3>Internal IT Team</h3>
        <ul>{''.join(f"<li>{icon('x','li-ico')}<span>{x}</span></li>" for x in internal_col)}</ul>
      </div>
    </div>
  </div>
</section>
<section class="section section-tight">
  <div class="wrap banner">
    <h2>Free IT Audit</h2>
    <p>Not sure where your IT stands today? Our free audit identifies risks, inefficiencies, and cost-saving opportunities across:</p>
    <ul class="pills">{''.join(f'<li>{a}</li>' for a in audit_areas)}</ul>
    <a class="btn btn-solid" href="contact.html">Get a Free IT Audit {icon('arrow','btn-ico')}</a>
  </div>
</section>"""

# ---------------- CLIENTS ----------------
industries = [
    ("school", "Schools &amp; Education", "Secure, FERPA-aware IT for K-12 and private schools.", "We support:",
     ["Device management", "Classroom technology", "Staff support", "Filtering &amp; security", "Network upgrades", "Student data protection"],
     "A safer, more reliable learning environment."),
    ("medical", "Medical &amp; Healthcare", "HIPAA-aligned IT support for practices that can't afford downtime.", "We support:",
     ["EMR/EHR systems", "Secure email", "Encrypted backups", "Access control", "Compliance documentation", "Cybersecurity protection"],
     "A secure, efficient practice with zero guesswork."),
    ("building", "Small &amp; Mid-Sized Businesses", "Reliable IT for businesses across all industries.", "We support:",
     ["Real estate", "Trades &amp; contractors", "Professional services", "Retail", "Nonprofits"],
     "Technology that supports your growth, not your stress."),
]
clients_body = f"""<section class="page-hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap">
    <p class="eyebrow">Clients</p>
    <h1>IT Solutions Tailored to Your Industry</h1>
    <div class="rule-glow" aria-hidden="true"></div>
    <p class="lead">Every industry has unique technology needs. Sparq delivers secure, compliant, and reliable IT support for Phoenix organizations.</p>
  </div>
</section>
<section class="section">
  <div class="wrap card-grid">
    {''.join(card(*s) for s in industries)}
  </div>
</section>
{cta("Let's build an IT strategy that fits your industry.")}"""

# ---------------- ABOUT ----------------
why = [("Experienced Team", "Our team of IT professionals has years of experience in delivering top-notch IT solutions.", "team"),
       ("Customer Satisfaction", "We prioritize customer satisfaction and strive to exceed your expectations.", "handshake"),
       ("Tailored Solutions", "We offer customized IT solutions that are tailored to meet your specific business needs.", "gear"),
       ("Proactive Approach", "We take a proactive approach to IT management, identifying and addressing potential issues before they become problems.", "monitor")]
pillars = [("Reliability and Excellence", "High-quality services and minimal downtime."),
           ("Proactive Support", "24/7 help desk to address IT issues promptly."),
           ("Security and Compliance", "Advanced cybersecurity and ITAR compliance."),
           ("Customized Solutions", "Tailored IT solutions to meet your specific needs."),
           ("Innovation and Growth", "Leveraging the latest technology for your success."),
           ("Transparency and Integrity", "Honest communication and ethical practices."),
           ("Customer Satisfaction", "Building lasting relationships through exceptional service.")]
about_body = f"""<section class="page-hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap">
    <p class="eyebrow">About</p>
    <h1>Why Choose Us?</h1>
    <div class="rule-glow" aria-hidden="true"></div>
  </div>
</section>
<section class="section">
  <div class="wrap why-grid">
    {''.join(f'<article class="why"><span class="ico-ring">{icon(i)}</span><div><h2>{t}</h2><p>{d}</p></div></article>' for t,d,i in why)}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2 class="section-title">Sparq 7 Pillar Commitment to You</h2>
    <p class="section-intro">At Sparq Technologies, we promise to deliver exceptional IT solutions with:</p>
    <ol class="pillars">
      {''.join(f'<li><span class="num">{n}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for n,(t,d) in enumerate(pillars,1))}
    </ol>
  </div>
</section>
{cta()}"""

# ---------------- CONTACT ----------------
included = ["Network performance review", "Cybersecurity risk scan", "Backup &amp; recovery check",
            "Email &amp; cloud configuration review", "Compliance alignment check",
            "Hardware &amp; lifecycle assessment", "IT documentation review"]
receive = ["A simple, easy-to-understand report", "A list of risks and opportunities",
           "Recommendations prioritized by impact", "Zero obligation to work with us"]
contact_body = f"""<section class="page-hero">
  <div class="circuit" aria-hidden="true"></div>
  <div class="wrap">
    <p class="eyebrow">Contact</p>
    <h1>Get a Free IT Audit</h1>
    <p class="tagline">No Pressure, No Sales Pitch</p>
    <div class="rule-glow" aria-hidden="true"></div>
    <p class="lead">We'll review your network, security, backups, and overall IT health, and give you a clear, actionable report.</p>
  </div>
</section>
<section class="section">
  <div class="wrap contact-grid">
    <div class="contact-info">
      <article class="card person">
        <span class="ico-ring">{icon('phone')}</span>
        <div>
          <h2>Talk to {CONTACT_NAME}</h2>
          <p>Prefer a conversation? Call or text Lane directly to schedule your free IT audit.</p>
          <a class="btn btn-solid" href="{PHONE_TEL}">{icon('phone','btn-ico')} {PHONE_DISPLAY}</a>
        </div>
      </article>
      <article class="card">
        <h2>What's Included in Your Free Audit</h2>
        {ul(included)}
      </article>
      <article class="card">
        <h2>What You'll Receive</h2>
        {ul(receive)}
      </article>
      <article class="card">
        <h2>Why We Offer This</h2>
        <p>Because most businesses don't know what's happening behind the scenes in their IT, and we believe in transparency.</p>
      </article>
    </div>
    <form class="card audit-form" id="audit-form" action="/api/audit" method="post" novalidate>
      <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
      <h2>Free IT Audit Form</h2>
      <p class="form-sub">Schedule your free IT audit, or call {CONTACT_NAME} today at <a href="{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
      <div class="row2">
        <label><span>First name <span aria-hidden="true" class="req">*</span></span><input name="first" autocomplete="given-name" required></label>
        <label>Last name<input name="last" autocomplete="family-name"></label>
      </div>
      <label>Company name<input name="company" autocomplete="organization"></label>
      <label><span>Email <span aria-hidden="true" class="req">*</span></span><input type="email" name="email" autocomplete="email" required></label>
      <label>Issues / Concerns<textarea name="issues" rows="5"></textarea></label>
      <button class="btn btn-solid" type="submit">Submit {icon('arrow','btn-ico')}</button>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>"""

os.makedirs(os.path.join(OUT, "css"), exist_ok=True)
os.makedirs(os.path.join(OUT, "js"), exist_ok=True)
page("index.html", "Home", "Sparq Technologies delivers modern, reliable managed IT, cybersecurity and cloud support for Phoenix businesses.", home)
page("services.html", "Services", "Managed IT, cybersecurity protection, and cloud and email support from Sparq Technologies.", services_body)
page("advantage.html", "Sparq Advantage", "Why a Sparq IT team beats the cost and risk of an internal IT hire.", adv_body)
page("clients.html", "Clients", "IT support tailored to schools, medical practices, and small and mid-sized businesses in Phoenix.", clients_body)
page("about.html", "About", "Why choose Sparq Technologies, and our 7 Pillar Commitment to you.", about_body)
page("contact.html", "Contact", "Request a free, no-obligation IT audit from Sparq Technologies.", contact_body)
print("built")
