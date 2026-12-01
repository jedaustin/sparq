// Mobile nav toggle and audit form submission
(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (btn && nav) {
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    btn.addEventListener('click', function () { setOpen(!nav.classList.contains('open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 960) setOpen(false); });
  }

  // ---- Subtle interactions ----
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  // Header glow once the page scrolls
  var header = document.querySelector('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Scroll reveal, staggered within each group
  var groups = ['.feature-grid > li', '.strip > li', '.card-grid > .card', '.why-grid > .why',
    '.pillars > li', '.compare-col', '.contact-info > .card', '.banner', '.section-title',
    '.section-intro', '.cta-inner'];
  var revealEls = [];
  groups.forEach(function (sel) {
    document.querySelectorAll(sel).forEach(function (el, i) {
      el.classList.add('reveal');
      el.style.setProperty('--d', String(i % 8));
      revealEls.push(el);
    });
  });
  var rules = document.querySelectorAll('.rule-glow');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var t = e.target;
        io.unobserve(t);
        t.classList.add('in');
        if (t.classList.contains('reveal')) {
          // hand the element back to its normal hover/transition styles once it has arrived
          var done = function (ev) {
            if (ev.target !== t || ev.propertyName !== 'opacity') return;
            t.removeEventListener('transitionend', done);
            t.classList.remove('reveal', 'in');
            t.style.removeProperty('--d');
          };
          t.addEventListener('transitionend', done);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
    rules.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  }

  // Cursor-follow glow on cards (mouse and trackpad only)
  var spots = document.querySelectorAll('.feature, .card, .why, .pillars > li, .compare-col, .strip, .banner');
  spots.forEach(function (el) {
    el.classList.add('spot');
    if (!fine) return;
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  // Hero ring leans slightly toward the pointer
  var ring = document.querySelector('.hero .ring');
  var hero = document.querySelector('.hero');
  if (ring && hero && fine && !reduce) {
    var raf = 0;
    hero.addEventListener('pointermove', function (e) {
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0;
        var r = ring.getBoundingClientRect();
        var dx = (e.clientX - (r.left + r.width / 2)) / window.innerWidth;
        var dy = (e.clientY - (r.top + r.height / 2)) / window.innerHeight;
        ring.style.transform = 'perspective(800px) rotateY(' + (dx * 10).toFixed(2) + 'deg) rotateX(' + (-dy * 10).toFixed(2) + 'deg)';
      });
    });
    hero.addEventListener('pointerleave', function () { ring.style.transform = ''; });
  }

  var form = document.getElementById('audit-form');
  if (!form) return;
  var MAIL_TO = 'ldubois@sparqaz.com';
  var status = form.querySelector('.form-status');
  var submit = form.querySelector('button[type=submit]');

  function mailtoFallback(d) {
    var body = 'Name: ' + d.first + ' ' + d.last + '\nCompany: ' + (d.company || '-') +
      '\nEmail: ' + d.email + '\n\nIssues / Concerns:\n' + (d.issues || '-');
    window.location.href = 'mailto:' + MAIL_TO + '?subject=' +
      encodeURIComponent('Free IT Audit request: ' + d.first + ' ' + d.last) +
      '&body=' + encodeURIComponent(body);
    status.textContent = 'Your email app should open with your request filled in. Just press Send.';
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var ok = true;
    form.querySelectorAll('[required]').forEach(function (f) {
      var bad = !f.value.trim() || (f.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value));
      f.classList.toggle('invalid', bad);
      f.setAttribute('aria-invalid', bad ? 'true' : 'false');
      if (bad) ok = false;
    });
    if (!ok) { status.textContent = 'Please fill in your first name and a valid email.'; return; }

    var d = {};
    new FormData(form).forEach(function (v, k) { d[k] = String(v).trim(); });
    submit.disabled = true;
    status.textContent = 'Sending...';

    fetch('/api/audit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { code: r.status, j: j }; }); })
      .then(function (res) {
        if (res.code === 200) {
          status.textContent = 'Thanks, ' + d.first + '! Your request is in. Lane will be in touch shortly.';
          form.reset();
        } else if (res.code === 429) {
          status.textContent = 'Too many requests from this connection. Please call 520.450.1643 instead.';
        } else {
          mailtoFallback(d);  // mail service not configured or unreachable
        }
      })
      .catch(function () { mailtoFallback(d); })
      .then(function () { submit.disabled = false; });
  });
})();
