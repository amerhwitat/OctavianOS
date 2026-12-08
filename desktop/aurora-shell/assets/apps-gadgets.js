/* Desktop gadgets for OctavianOS.
 *
 * The rail is read-only in the browser checkout: the clock and the session
 * card read real values from the page, and weather never contacts a service
 * until the user presses the location button and grants the browser prompt.
 * Nothing is fetched on boot and no location is stored.
 */
(function () {
  "use strict";
  const A = window.Aurora;
  if (!A) return;
  const { el } = A;

  const LABELS = {
    en: {
      gadgets: "Desktop Gadgets",
      clock: "Local time",
      session: "Session",
      weather: "Weather",
      location: "Location",
      useLocation: "Use my location for weather",
      notShared: "Not shared — requested only when you press the button",
      consent: "Press the button to request browser location permission",
      waiting: "Waiting for permission…",
      unsupported: "Geolocation is not supported in this browser",
      denied: "Location permission denied or unavailable",
      failed: "Forecast unavailable"
    },
    ar: {
      gadgets: "أدوات سطح المكتب",
      clock: "الوقت المحلي",
      session: "الجلسة",
      weather: "الطقس",
      location: "الموقع",
      useLocation: "استخدم موقعي للطقس",
      notShared: "غير مُشارَك — يُطلب فقط عند الضغط على الزر",
      consent: "اضغط الزر لطلب إذن الموقع من المتصفح",
      waiting: "بانتظار الإذن…",
      unsupported: "تحديد الموقع غير مدعوم في هذا المتصفح",
      denied: "تم رفض إذن الموقع أو أنه غير متاح",
      failed: "تعذّر جلب التوقعات"
    }
  };

  let labels = LABELS.en;
  const nodes = {};

  function sessionText() {
    const parts = [];
    parts.push((navigator.hardwareConcurrency || "?") + " cores");
    if (navigator.deviceMemory) parts.push(navigator.deviceMemory + " GB memory class");
    parts.push(window.innerWidth + "×" + window.innerHeight + " viewport");
    parts.push((document.documentElement.dir || "ltr").toUpperCase());
    return parts.join(" · ");
  }

  function tick() {
    if (!nodes.clock) return;
    nodes.clock.textContent = new Intl.DateTimeFormat(document.documentElement.lang || undefined, {
      dateStyle: "medium", timeStyle: "medium"
    }).format(new Date());
    if (nodes.session) nodes.session.textContent = sessionText();
  }

  function applyLabels(strings) {
    labels = Object.assign({}, LABELS[document.documentElement.lang === "ar" ? "ar" : "en"], strings || {});
    if (nodes.title) nodes.title.setAttribute("aria-label", labels.gadgets);
    if (nodes.clockName) nodes.clockName.textContent = labels.clock;
    if (nodes.sessionName) nodes.sessionName.textContent = labels.session;
    if (nodes.weatherName) nodes.weatherName.textContent = labels.weather;
    if (nodes.locationName) nodes.locationName.textContent = labels.location;
    if (nodes.button) nodes.button.textContent = labels.useLocation;
    if (nodes.place && nodes.place.dataset.state === "unset") nodes.place.textContent = labels.notShared;
    if (nodes.weather && nodes.weather.dataset.state === "consent") nodes.weather.textContent = labels.consent;
    tick();
  }

  function card(title, detail) {
    const node = el("section", "card");
    const name = el("strong", "name", title);
    const meta = el("div", "meta", detail);
    node.append(name, meta);
    return { node, name, meta };
  }

  function mountGadgets() {
    const desktop = document.querySelector("#desktop");
    if (!desktop || document.querySelector("#desktopGadgets")) return;

    const host = el("aside", "desktop-gadgets");
    host.id = "desktopGadgets";
    host.setAttribute("aria-label", labels.gadgets);

    const clock = card(labels.clock, "—");
    clock.node.id = "gadgetClock";
    nodes.clockName = clock.name;
    nodes.clock = clock.meta;

    const session = card(labels.session, sessionText());
    session.node.id = "gadgetSession";
    nodes.sessionName = session.name;
    nodes.session = session.meta;

    const weather = card(labels.weather, labels.consent);
    weather.node.id = "gadgetWeather";
    weather.meta.dataset.state = "consent";
    nodes.weatherName = weather.name;
    nodes.weather = weather.meta;

    const place = card(labels.location, labels.notShared);
    place.node.id = "gadgetLocation";
    place.meta.dataset.state = "unset";
    nodes.locationName = place.name;
    nodes.place = place.meta;

    const button = el("button", "btn small", labels.useLocation);
    button.type = "button";
    button.addEventListener("click", requestWeather);
    nodes.button = button;
    nodes.title = host;

    host.append(clock.node, session.node, weather.node, place.node, button);
    desktop.appendChild(host);

    tick();
    setInterval(tick, 1000);
    window.addEventListener("resize", tick);
  }

  // Explicit consent: only here do we ask the browser for coordinates.
  function requestWeather() {
    if (!navigator.geolocation) {
      if (nodes.weather) nodes.weather.textContent = labels.unsupported;
      return;
    }
    if (nodes.weather) nodes.weather.textContent = labels.waiting;
    navigator.geolocation.getCurrentPosition(async (position) => {
      const latitude = position.coords.latitude;
      const longitude = position.coords.longitude;
      if (nodes.place) nodes.place.textContent = latitude.toFixed(2) + ", " + longitude.toFixed(2);
      try {
        const url = "https://api.open-meteo.com/v1/forecast?latitude=" + encodeURIComponent(latitude) +
          "&longitude=" + encodeURIComponent(longitude) +
          "&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&timezone=auto";
        const response = await fetch(url);
        if (!response.ok) throw new Error("HTTP " + response.status);
        const current = (await response.json()).current || {};
        if (nodes.weather) {
          nodes.weather.textContent = current.temperature_2m + "°C · feels " + current.apparent_temperature +
            "°C · humidity " + current.relative_humidity_2m + "% · wind " + current.wind_speed_10m + " km/h";
        }
      } catch (error) {
        if (nodes.weather) nodes.weather.textContent = labels.failed + ": " + error.message;
      }
    }, (error) => {
      if (nodes.weather) nodes.weather.textContent = labels.denied + ": " + error.message;
    }, { maximumAge: 300000, timeout: 10000 });
  }

  document.addEventListener("aurora:ready", mountGadgets);
  document.addEventListener("aurora:language", (event) => applyLabels(event.detail && event.detail.strings));
  if (document.readyState !== "loading") mountGadgets();
  else document.addEventListener("DOMContentLoaded", mountGadgets);

  A.registerApp({
    id: "gadgets",
    name: "Desktop Gadgets",
    glyph: "🌤",
    render(body) {
      const wrap = el("div", "content");
      wrap.appendChild(el("h3", "", labels.gadgets));
      [labels.clock, labels.weather, labels.location].forEach((label) => {
        const item = el("div", "card");
        item.appendChild(el("strong", "name", label));
        wrap.appendChild(item);
      });
      const note = el("div", "status", "Clock and session values are read from this browser session. Weather contacts Open-Meteo only after you grant location permission; nothing is requested automatically.");
      const button = el("button", "btn primary", labels.useLocation);
      button.type = "button";
      button.addEventListener("click", requestWeather);
      wrap.append(note, button);
      body.appendChild(wrap);
      applyLabels(labels);
    }
  });
  A.registerPanel({ id: "gadgets", name: "Desktop Gadgets", glyph: "🌤", app: "gadgets", category: "desktop" });
})();
