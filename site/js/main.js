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
