/* GreyLabelForexNet theme: the few things WordPress needs on top of the HTML site's scripts. No styles of its own. */
(() => {
  const cfg = window.fglWp || {};
  const home = cfg.home || '/';
  // Path of a URL inside the site, e.g. "/about-us/why-choose-us/".
  const sitePath = url => {
    try {
      const u = new URL(url, location.href);
      if (u.origin !== location.origin) return null;
      let p = u.pathname.startsWith(home) ? '/' + u.pathname.slice(home.length) : u.pathname;
      return p.endsWith('/') ? p : p + '/';
    } catch (e) { return null; }
  };

  // Menu state of the current page, as each page of the HTML site writes it (current item, open sub-menu...).
  // Recorded from the HTML site by the theme builder: [region, element number, attribute, value or null].
  const NAV = {"count":[55,58],"routes":{"/tools-for-brokers/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]],"/tools-for-brokers/mt-plugins/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]],"/tools-for-brokers/risk-management/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]],"/tools-for-brokers/payment-gateways/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]],"/tools-for-brokers/reports/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]],"/tools-for-brokers/copy-trading/":[[0,7,"height","32"],[0,7,"width","176"],[0,12,"height","32"],[0,12,"width","176"]]}};
  const REGIONS = [".page-wrapper > a.gl-skip, .page-wrapper > header", ".page-wrapper > footer"];
  const here = sitePath(location.href) || '/';
  const changes = NAV.routes[here];
  if (changes) {
    const lists = REGIONS.map(sel => {
      const out = [];
      document.querySelectorAll(sel).forEach(n => { out.push(n, ...n.querySelectorAll('*')); });
      return out;
    });
    if (lists.every((l, i) => l.length === NAV.count[i])) {
      changes.forEach(([r, i, name, value]) => {
        const el = lists[r][i];
        if (value === null) el.removeAttribute(name); else el.setAttribute(name, value);
      });
    }
  }

  // Logged in: the WordPress toolbar sits on top of the page, so the fixed header starts below it.
  const header = document.querySelector(".page-wrapper > header");
  const bar = document.getElementById('wpadminbar');
  if (header && bar) {
    const place = () => { header.style.top = getComputedStyle(bar).position === 'fixed' ? bar.offsetHeight + 'px' : ''; };
    place();
    addEventListener('resize', place);
  }

  // Webflow marks links to the current page with "w--current", but only links written as relative addresses; the
  // theme's links are full addresses (home_url), so the theme marks them the same way.
  const pageUrl = location.href.split('#')[0];
  document.querySelectorAll('a[href]').forEach(a => {
    const href = a.getAttribute('href');
    if (!href || href.charAt(0) === '#' || a.hash.length > 1) return;
    if (a.href.split('#')[0] === pageUrl) a.classList.add('w--current');
  });
})();
