/* Portable Arabic/English language + direction switch for Aurora shells that do
 * not embed their own locale layer. Adds a taskbar button, persists the choice,
 * flips document direction, and localises the menu bar, taskbar and launcher
 * labels. It augments window.Aurora without replacing any existing app. */
(function () {
  "use strict";
  const STRINGS = {
    en: {
      file: "File", edit: "Edit", view: "View", go: "Go", window: "Window", help: "Help",
      desktop: "Desktop", search: "Search", applications: "Applications", panels: "Panels",
      searchPlaceholder: "Search apps, panels and settings…", language: "Language",
      switchLanguage: "Switch language (English / العربية)", start: "Start", network: "Network",
      voiceconnect: "VoiceConnect", settings: "Settings"
    },
    ar: {
      file: "ملف", edit: "تحرير", view: "عرض", go: "انتقال", window: "نافذة", help: "مساعدة",
      desktop: "سطح المكتب", search: "بحث", applications: "التطبيقات", panels: "اللوحات",
      searchPlaceholder: "ابحث في التطبيقات ولوحات التحكم والإعدادات…", language: "اللغة",
      switchLanguage: "تبديل اللغة (العربية / English)", start: "ابدأ", network: "الشبكة",
      voiceconnect: "VoiceConnect", settings: "الإعدادات"
    }
  };
  let active = "en";

  function stored(key) {
    try { return localStorage.getItem("aurora." + key); } catch (_) { return null; }
  }
  function store(key, value) {
    try { localStorage.setItem("aurora." + key, value); } catch (_) { /* private mode */ }
  }

  function ensureButton() {
    if (document.getElementById("tbLang")) return document.getElementById("tbLang");
    const host = document.querySelector("#taskbar .tb-right") || document.querySelector("#taskbar");
    if (!host) return null;
    const button = document.createElement("button");
    button.className = "tb-btn";
    button.id = "tbLang";
    button.type = "button";
    button.textContent = "EN";
    const anchor = host.querySelector("#tbTrayNet") || host.querySelector(".clock");
    host.insertBefore(button, anchor || null);
    return button;
  }

  function localize(strings) {
    document.querySelectorAll("#mbMenus button[data-menu]").forEach((button) => {
      const key = button.dataset.menu === "app" ? "file" : button.dataset.menu;
      if (strings[key]) button.textContent = strings[key];
    });
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      if (strings[node.dataset.i18n]) node.textContent = strings[node.dataset.i18n];
    });
    const search = document.getElementById("smSearch");
    if (search && strings.searchPlaceholder) search.placeholder = strings.searchPlaceholder;
    const start = document.getElementById("startMenu");
    if (start) {
      const headings = start.querySelectorAll("h3");
      if (headings[0]) headings[0].textContent = strings.applications;
      if (headings[1]) headings[1].textContent = strings.panels;
    }
    const map = {
      tbStart: ["title", "start"],
      tbSearch: ["title", "search"],
      tbTrayNet: ["title", "network"],
      tbTrayVoice: ["title", "voiceconnect"],
      tbLang: ["title", "switchLanguage"],
      mbQuick: ["title", "settings"]
    };
    Object.entries(map).forEach(([id, pair]) => {
      const node = document.getElementById(id);
      if (node && strings[pair[1]]) node.setAttribute(pair[0], strings[pair[1]]);
    });
    const desktopLabel = document.getElementById("tbDesktopLabel");
    if (desktopLabel) desktopLabel.textContent = strings.desktop;
  }

  async function applyLanguage(language, persist) {
    let resolved = language;
    if (!resolved || resolved === "auto") {
      const browser = (navigator.languages && navigator.languages[0]) || navigator.language || "en";
      resolved = String(browser).toLowerCase().startsWith("ar") ? "ar" : "en";
    }
    resolved = resolved === "ar" ? "ar" : "en";
    active = resolved;
    document.documentElement.lang = resolved;
    document.documentElement.dir = resolved === "ar" ? "rtl" : "ltr";
    const strings = Object.assign({}, STRINGS[resolved]);
    if (resolved === "ar") {
      try {
        const response = await fetch("../localization/ar-SA.json", { cache: "no-store" });
        if (response.ok) Object.assign(strings, (await response.json()).strings || {});
      } catch (_) { /* embedded taskbar strings remain usable */ }
    }
    localize(strings);
    const button = ensureButton();
    if (button) {
      button.textContent = resolved === "ar" ? "ع" : "EN";
      button.setAttribute("aria-pressed", String(resolved === "ar"));
      button.title = strings.switchLanguage;
    }
    if (persist !== false) {
      store("language", resolved);
      store("direction", resolved === "ar" ? "rtl" : "ltr");
    }
    document.dispatchEvent(new CustomEvent("aurora:language", {
      detail: { language: resolved, direction: resolved === "ar" ? "rtl" : "ltr", strings }
    }));
    return resolved;
  }

  function toggleLanguage() {
    return applyLanguage(active === "ar" ? "en" : "ar");
  }

  function install() {
    if (!window.Aurora) return false;
    if (!window.Aurora.applyLanguage) {
      window.Aurora.applyLanguage = applyLanguage;
      window.Aurora.toggleLanguage = toggleLanguage;
      window.Aurora.language = () => active;
    }
    const button = ensureButton();
    if (button && !button.dataset.bound) {
      button.dataset.bound = "1";
      button.addEventListener("click", (event) => {
        event.stopPropagation();
        toggleLanguage();
      });
    }
    const saved = stored("language") || (stored("direction") === "rtl" ? "ar" : "en");
    applyLanguage(saved, false);
    return true;
  }

  if (!install()) {
    document.addEventListener("DOMContentLoaded", install, { once: true });
    window.addEventListener("load", install, { once: true });
  }
})();
