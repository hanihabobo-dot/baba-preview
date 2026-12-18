/* Baba Law Firm — site behaviour. No dependencies and no third-party requests
   unless the visitor consents to an optional technology (or loads the map). */
(function () {
  'use strict';

  var doc = document.documentElement;
  window.BLF_READY = true;
  var shotMode = /[?&]shot=1/.test(location.search); // headless screenshots: final state, no banner
  var reduceMotion = shotMode || window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function store(key, val) {
    try {
      if (val === undefined) return JSON.parse(localStorage.getItem(key));
      localStorage.setItem(key, JSON.stringify(val));
    } catch (e) { return null; }
  }

  var MSG = {
    required: 'This field is required.',
    confirm: 'Please confirm to continue.',
    email: 'Enter an email address in the format name@example.com.',
    tel: 'Enter a telephone number using digits, spaces and an optional +.',
    emailRefused: 'This email address could not be accepted. Please check it for typing errors.',
    summary: 'Please correct the following',
    map: 'Map'
  };
  if (window.BLF_MSG) Object.keys(MSG).forEach(function (k) { if (window.BLF_MSG[k]) MSG[k] = window.BLF_MSG[k]; }); // translated pages

  /* ---------- Year ---------- */
  $$('[data-year]').forEach(function (el) { el.textContent = String(new Date().getFullYear()); });

  /* ---------- Header: solid after scrolling past the hero; hides on the way down ---------- */
  var header = $('[data-header]');
  if (header) {
    var overlay = header.classList.contains('is-overlay');
    var lastY = window.scrollY;
    var onScroll = function () {
      var y = window.scrollY;
      if (overlay) header.classList.toggle('is-solid', y > 40);
      if (!doc.classList.contains('menu-open')) {
        header.classList.toggle('is-hidden', y > 480 && y > lastY + 4);
        if (y < lastY - 4) header.classList.remove('is-hidden');
      }
      lastY = y;
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    header.addEventListener('focusin', function () { header.classList.remove('is-hidden'); });
  }

  /* ---------- Language menu: closes on a click elsewhere or Esc; keeps the place on the page ---------- */
  var lang = $('[data-lang]');
  if (lang) {
    document.addEventListener('click', function (e) { if (lang.open && !lang.contains(e.target)) lang.open = false; });
    lang.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && lang.open) { lang.open = false; $('summary', lang).focus(); }
    });
    // the sections have the same #names in every language
    $$('a', lang).forEach(function (a) { a.addEventListener('click', function () { if (location.hash.length > 1) a.hash = location.hash; }); });
  }

  /* ---------- Mobile menu (modal, focus-trapped, Esc to close) ---------- */
  var menu = $('[data-menu]');
  var openBtn = $('[data-menu-open]');
  var closeBtn = $('[data-menu-close]');
  function focusables(ctx) {
    return $$('a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])', ctx)
      .filter(function (el) { return el.offsetParent !== null; });
  }
  function openMenu() {
    menu.hidden = false;
    menu.classList.add('is-open');
    doc.classList.add('menu-open');
    openBtn.setAttribute('aria-expanded', 'true');
    (closeBtn || focusables(menu)[0]).focus();
  }
  function closeMenu(returnFocus) {
    menu.classList.remove('is-open');
    menu.hidden = true;
    doc.classList.remove('menu-open');
    openBtn.setAttribute('aria-expanded', 'false');
    if (returnFocus !== false) openBtn.focus();
  }
  if (menu && openBtn) {
    openBtn.addEventListener('click', openMenu);
    if (closeBtn) closeBtn.addEventListener('click', function () { closeMenu(); });
    menu.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); closeMenu(); return; }
      if (e.key !== 'Tab') return;
      var f = focusables(menu);
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { closeMenu(false); }); });
    // the width where the six links replace the menu button (00-base.css: 64 em, 1024 px at the default text size)
    window.addEventListener('resize', function () { if (!menu.hidden && window.matchMedia('(min-width: 64em)').matches) closeMenu(false); });
  }

  /* ---------- Consent ----------
     The optional categories come from the build (body[data-optional]); with none,
     there is no banner and Cookie Settings shows the register only.
     Contract: nothing optional loads before an explicit "true" for its category. */
  var OPTIONAL = (document.body.getAttribute('data-optional') || '').split(',').filter(Boolean);
  var CONSENT_KEY = 'blf-consent-v2';
  var banner = $('[data-cookie-banner]');
  var dialog = $('[data-cookie-dialog]');
  var consent = store(CONSENT_KEY);
  if (consent && OPTIONAL.some(function (k) { return !(k in consent); })) consent = null; // new category: ask again

  var loaders = {
    analytics: function () {
      /* Load the chosen analytics tool here, only after consent. */
      if (typeof window.BLF_LOAD_ANALYTICS === 'function') window.BLF_LOAD_ANALYTICS();
    },
    maps: function () { $$('[data-map]').forEach(loadMap); }
  };
  var loaded = {};

  /* Floating WhatsApp button: where the banner reaches its corner (phones), the button sits above the banner until
     it closes; when that would put it on the header (landscape phones), it waits out of sight instead. */
  var wa = $('[data-wa-float]');
  function placeWa() {
    if (!wa) return;
    var lift = 0, hide = false;
    wa.hidden = false;   // measured in its corner
    if (banner && !banner.hidden) {
      var b = banner.getBoundingClientRect();
      var w = wa.getBoundingClientRect();
      if (b.right > w.left - 8 && b.left < w.right + 8) {   // the corner is on the left on right-to-left pages
        lift = banner.offsetHeight + 12;
        hide = b.top - 12 - wa.offsetHeight < (header ? header.offsetHeight : 0) + 8;
      }
    }
    wa.hidden = hide;
    wa.style.setProperty('--wa-lift', (hide ? 0 : lift) + 'px');
  }
  if (banner && window.ResizeObserver) new ResizeObserver(placeWa).observe(banner); // also when the fonts arrive
  window.addEventListener('resize', placeWa);

  /* WhatsApp links: wa.me opens the app on phones and tablets, but on a computer it shows WhatsApp's download
     page, so there they open the chat in WhatsApp Web in a new tab. */
  var touchDevice = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) ||
    (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);   // iPadOS reports itself as a Mac
  if (!touchDevice) {
    $$('a[href^="https://wa.me/"]').forEach(function (link) {
      link.href = 'https://web.whatsapp.com/send?phone=' + link.getAttribute('href').replace(/\D/g, '');
      link.target = '_blank';
    });
  }

  function applyConsent(c) {
    OPTIONAL.forEach(function (k) {
      doc.setAttribute('data-consent-' + k, c && c[k] ? 'granted' : 'denied');
      if (c && c[k] && !loaded[k] && loaders[k]) { loaded[k] = true; loaders[k](); }
    });
  }
  function saveConsent(c) {
    c.ts = new Date().toISOString();
    consent = c;
    store(CONSENT_KEY, c);
    if (banner) banner.hidden = true;
    placeWa();
    applyConsent(c);
  }
  function all(v) { var c = {}; OPTIONAL.forEach(function (k) { c[k] = v; }); return c; }
  function openSettings() {
    $$('[data-consent-toggle]').forEach(function (input) {
      input.checked = !!(consent && consent[input.getAttribute('data-consent-toggle')]);
    });
    if (dialog && typeof dialog.showModal === 'function') dialog.showModal();
  }

  if (OPTIONAL.length && !consent && banner && !shotMode) banner.hidden = false;
  placeWa();
  applyConsent(consent);

  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-consent], [data-cookie-settings]');
    if (!t) return;
    if (t.hasAttribute('data-cookie-settings')) { e.preventDefault(); openSettings(); return; }
    var action = t.getAttribute('data-consent');
    if (action === 'accept') saveConsent(all(true));
    if (action === 'reject') saveConsent(all(false));
    if (action === 'save') {
      var c = all(false);
      $$('[data-consent-toggle]').forEach(function (i) { c[i.getAttribute('data-consent-toggle')] = i.checked; });
      saveConsent(c);
    }
  });

  /* ---------- Map: loads only on request (or with Maps consent) ---------- */
  function loadMap(box) {
    if (!box || box.dataset.loaded) return;
    var iframe = document.createElement('iframe');
    iframe.src = box.getAttribute('data-map-src');
    iframe.title = box.getAttribute('data-map-title') || MSG.map;
    iframe.loading = 'lazy';
    iframe.referrerPolicy = 'no-referrer-when-downgrade';
    iframe.setAttribute('allowfullscreen', '');
    box.innerHTML = '';
    box.appendChild(iframe);
    box.dataset.loaded = 'true';
    box.classList.add('is-loaded');
  }
  $$('[data-map-load]').forEach(function (b) {
    b.addEventListener('click', function () { loadMap(b.closest('[data-map]')); });
  });

  /* ---------- Enquiry form: accessible validation, then submission ---------- */
  function control(field) { return $('input:not([type="hidden"]), textarea, select', field); }
  function validateField(field) {
    var input = control(field);
    if (!input) return true;
    var err = $('.field-error', field);
    var msg = '';
    var v = input.type === 'checkbox' ? input.checked : input.value.trim();
    if (input.required && !v) msg = input.type === 'checkbox' ? MSG.confirm : MSG.required;
    if (!msg && input.type === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = MSG.email;
    if (!msg && input.type === 'tel' && v && !/^[+()\d\s.-]{6,}$/.test(v)) msg = MSG.tel;
    field.classList.toggle('is-invalid', !!msg);
    input.setAttribute('aria-invalid', msg ? 'true' : 'false');
    if (err) err.textContent = msg;
    return !msg;
  }

  $$('form[data-form]').forEach(function (form) {
    // The firm's own form script sends the enquiries it kept back once they are due, each time it is asked; opening
    // the Contact page asks it, so they do not wait for the next enquiry.
    var script = form.getAttribute('data-endpoint');
    if (script && /\.php$/.test(script) && window.fetch) {
      fetch(script, { method: 'HEAD', redirect: 'manual', credentials: 'omit' }).catch(function () {});
    }
    var summary = $('[data-error-summary]', form);
    var fields = $$('.field', form);
    fields.forEach(function (field) {
      var input = control(field);
      if (!input) return;
      input.addEventListener('blur', function () { if (field.classList.contains('is-invalid') || (input.type !== 'checkbox' && input.value)) validateField(field); });
      input.addEventListener('change', function () { if (field.classList.contains('is-invalid')) validateField(field); });
    });
    function show(id) {
      var el = document.getElementById(id);
      form.hidden = true;
      if (el) { el.hidden = false; el.focus(); }
    }
    // No form service on the live site: the enquiry goes into a new email in the visitor's own email app. The form
    // stays filled in, and a note says where to write if no email opened.
    function composeEmail(to) {
      var subject = '', message = '', lines = [];
      fields.forEach(function (f) {
        var i = control(f);
        if (!i || i.type === 'checkbox') return;
        var v = i.value.trim();
        if (i.name === 'subject') subject = v;
        else if (i.name === 'message') message = v;
        else if (v) lines.push((f.getAttribute('data-label') || i.name) + ': ' + v);
      });
      location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(lines.join('\r\n') + '\r\n\r\n' + message);
      var note = document.getElementById('enquiry-mailto');
      if (note) { note.hidden = false; note.focus(); }
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var invalid = fields.filter(function (f) { return !validateField(f); });
      if (invalid.length) {
        if (summary) {
          summary.innerHTML = '';
          var h = document.createElement('p');
          h.className = 'error-summary-title';
          h.textContent = MSG.summary;
          var ul = document.createElement('ul');
          invalid.forEach(function (f) {
            var i = control(f);
            var li = document.createElement('li');
            var a = document.createElement('a');
            a.href = '#' + i.id;
            a.textContent = (f.getAttribute('data-label') || i.name) + ': ' + $('.field-error', f).textContent;
            a.addEventListener('click', function (ev) { ev.preventDefault(); i.focus(); });
            li.appendChild(a);
            ul.appendChild(li);
          });
          summary.appendChild(h);
          summary.appendChild(ul);
          summary.hidden = false;
          summary.focus();
        } else {
          control(invalid[0]).focus();
        }
        return;
      }
      if (summary) summary.hidden = true;
      var button = $('button[type="submit"]', form);
      var fail = document.getElementById('enquiry-failure');
      function failed() {                                        // the form stays, so the visitor can retry
        if (button) button.disabled = false;
        if (fail) { fail.hidden = false; fail.focus(); }
      }
      var hp = $('.hp input', form);
      if (hp && hp.value) { failed(); return; }                  // the hidden field is filled in: nothing is sent
      var endpoint = form.getAttribute('data-endpoint');
      var mailto = form.getAttribute('data-mailto');
      if (mailto) { composeEmail(mailto); return; }                       // live site without a form service
      if (!endpoint) { show(form.getAttribute('data-success')); return; } // preview: nothing is sent
      if (fail) fail.hidden = true;                              // a new try clears the note of a failed one
      if (button) button.disabled = true;
      // Sent only when the answer says so ({"ok": true}); an error page, a redirect to another page or a script
      // that did not run is not.
      fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) {
          return r.json().then(function (d) {
            if (r.ok && d && d.ok === true) { show(form.getAttribute('data-success')); return; }
            var email = $('input[type="email"]', form);
            var field = email && email.closest('.field');
            if (d && d.code === 'invalid-email' && field) {      // the server checks addresses more strictly
              if (button) button.disabled = false;
              field.classList.add('is-invalid');
              email.setAttribute('aria-invalid', 'true');
              var err = $('.field-error', field);
              if (err) err.textContent = MSG.emailRefused;
              email.focus();
              return;
            }
            failed();
          });
        })
        .catch(failed);
    });
  });

  /* ---------- Reveal on scroll (restrained) ---------- */
  var revealEls = $$('.reveal, .reveal-stagger');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }
})();
