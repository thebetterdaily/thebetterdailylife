/* Newsletter signup box on the episode pages. Posts to /join (functions/join.js), same as the home page. */
(function () {
  var form = document.getElementById('letter'), em = document.getElementById('em'), hp = document.getElementById('hp'), msg = document.getElementById('joinMsg'), busy = false;
  if (!form || !em || !window.fetch) return;
  form.noValidate = true;
  function failed() {
    busy = false;
    msg.innerHTML = 'That did not go through. You can also <a href="https://thebetterdaily.beehiiv.com/subscribe">sign up on Beehiiv</a>.';
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var email = em.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { msg.textContent = 'Please enter a valid email address.'; em.focus(); return; }
    if (busy) return;
    busy = true; msg.textContent = 'Sending…';
    fetch('/join', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: email, company: hp.value, from: 'episode' }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { return r.ok && d.ok; }); })
      .then(function (ok) {
        if (!ok) return failed();
        busy = false; em.value = ''; msg.textContent = 'You are in. Look for a welcome email.';
      })
      .catch(failed);
  });
})();
