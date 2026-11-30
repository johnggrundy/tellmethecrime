(() => {
  const MEASUREMENT_ID = "G-DNLQ5SR6VM";

  if (!/^G-[A-Z0-9]+$/i.test(MEASUREMENT_ID)) return;

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };

  const script = document.createElement("script");
  script.async = true;
  script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(MEASUREMENT_ID);
  document.head.appendChild(script);

  window.gtag("js", new Date());
  window.gtag("config", MEASUREMENT_ID, {
    send_page_view: true
  });
})();

// Cloudflare Web Analytics (separate site property; Google Analytics remains unchanged).
(() => {
  if (document.querySelector('script[src*="static.cloudflareinsights.com/beacon.min.js"]')) return;
  const beacon = document.createElement("script");
  beacon.type = "module";
  beacon.src = "https://static.cloudflareinsights.com/beacon.min.js";
  beacon.setAttribute("data-cf-beacon", JSON.stringify({token: "a482542b8e424291a1b1064284389847"}));
  document.head.appendChild(beacon);
})();
