(function () {
  'use strict';
  var root = document.documentElement;

  // ---------- Dark / light switch (remembers the visitor's choice) ----------
  var toggle = document.querySelector('.theme-toggle');
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  function applyTheme(t) {
    root.setAttribute('data-theme', t);
    toggle.setAttribute('aria-label', t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    if (themeMeta) themeMeta.setAttribute('content', t === 'dark' ? '#161618' : '#ffffff');
  }
  applyTheme(root.getAttribute('data-theme') || 'dark');
  toggle.addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });

  // ---------- Footer year ----------
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // ---------- "Email copied" notice ----------
  var toast = document.getElementById('toast');
  var toastTimer;
  function showToast(msg) {
    toast.textContent = msg;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 2600);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy') ? resolve() : reject(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  var emailBtn = document.getElementById('copy-email');
  if (emailBtn) {
    emailBtn.addEventListener('click', function () {
      var email = emailBtn.getAttribute('data-email');
      copyText(email).then(function () {
        showToast('Email copied to clipboard');
      }, function () {
        showToast(email);
      });
      if (window.goatcounter && window.goatcounter.count) {
        window.goatcounter.count({ path: 'email-copied', title: 'Email copied', event: true });
      }
    });
  }

  // ---------- Highlight the section you're reading ----------
  var links = document.querySelectorAll('.nav-links a[data-section]');
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('data-section')] = a; });
  function setActive(id) {
    links.forEach(function (a) { a.classList.toggle('active', a.getAttribute('data-section') === id); });
  }
  if ('IntersectionObserver' in window) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) setActive(byId[e.target.id] ? e.target.id : null);
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('main section[id]').forEach(function (s) { spy.observe(s); });

    // ---------- Gentle fade-in ----------
    var reveal = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); reveal.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -10% 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { reveal.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  // ---------- Substack articles (posts.json is refreshed automatically) ----------
  var list = document.getElementById('posts');
  var empty = document.getElementById('posts-empty');
  var MAX_POSTS = 6;

  function safeUrl(u) {
    try { var p = new URL(u); return p.protocol === 'https:' ? p.href : null; } catch (e) { return null; }
  }

  fetch('posts.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) {
      if (!data) { empty.hidden = false; return; }
      var home = safeUrl(data.substackUrl || '');
      if (home) {
        document.querySelectorAll('.substack-link').forEach(function (a) { a.href = home; });
      }
      var posts = (data.posts || []).slice(0, MAX_POSTS);
      if (!posts.length) { empty.hidden = false; return; }
      posts.forEach(function (p) {
        var url = safeUrl(p.url);
        if (!url || !p.title) return;
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = url; a.target = '_blank'; a.rel = 'noopener';
        var text = document.createElement('span');
        var title = document.createElement('span');
        title.className = 'post-title';
        title.textContent = p.title;
        text.appendChild(title);
        var arrow = document.createElement('span');
        arrow.className = 'arrow';
        arrow.setAttribute('aria-hidden', 'true');
        arrow.textContent = '↗';
        a.appendChild(text);
        a.appendChild(arrow);
        li.appendChild(a);
        list.appendChild(li);
      });
      if (!list.children.length) empty.hidden = false;
    })
    .catch(function () { empty.hidden = false; });
})();
