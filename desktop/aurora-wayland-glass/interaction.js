/* Aurora desktop interaction layer.
 * This is browser-shell behavior only; it is not a native compositor or GPU driver.
 */
(() => {
  "use strict";
  const desktop = document.querySelector(".desktop");
  const shortcuts = [...document.querySelectorAll(".shortcut")];
  if (!desktop || !shortcuts.length) return;

  const storageKey = "octavian.aurora.shortcut-layout.v1";
  const scaleKey = "octavian.aurora.shortcut-scale.v1";
  let selected = null;
  let pendingClick = 0;
  let drag = null;
  let moved = false;

  const notify = (message) => {
    const toast = document.getElementById("toast");
    if (toast) {
      toast.textContent = message;
      toast.classList.add("show");
      clearTimeout(notify.timer);
      notify.timer = setTimeout(() => toast.classList.remove("show"), 2600);
    }
  };
  const readJson = (key, fallback) => {
    try {
      const value = JSON.parse(localStorage.getItem(key) || "null");
      return value && typeof value === "object" ? value : fallback;
    } catch (_) { return fallback; }
  };
  const persistLayout = () => {
    const layout = {};
    shortcuts.forEach((item, index) => {
      if (item.dataset.positioned === "true") {
        layout[index] = { left: item.style.left, top: item.style.top };
      }
    });
    try { localStorage.setItem(storageKey, JSON.stringify(layout)); } catch (_) {}
  };
  const saved = readJson(storageKey, {});
  shortcuts.forEach((item, index) => {
    const position = saved[index];
    if (position && /^\d+(?:\.\d+)?px$/.test(position.left) &&
        /^\d+(?:\.\d+)?px$/.test(position.top)) {
      item.style.position = "absolute";
      item.style.left = position.left;
      item.style.top = position.top;
      item.style.width = "80px";
      item.dataset.positioned = "true";
    }
    item.setAttribute("aria-selected", "false");
    item.setAttribute("draggable", "false");
    item.addEventListener("click", (event) => {
      event.preventDefault();
      if (moved) { moved = false; return; }
      clearTimeout(pendingClick);
      const count = Math.min(event.detail || 1, 3);
      if (count === 1) {
        pendingClick = setTimeout(() => {
          shortcuts.forEach(node => node.setAttribute("aria-selected", "false"));
          item.setAttribute("aria-selected", "true");
          selected = item;
          notify(item.innerText.trim() + " selected · double-click to open");
        }, 280);
      } else if (count === 2) {
        /* Defer the double-click action briefly so a third click can be
           distinguished instead of navigating away before triple-click. */
        pendingClick = setTimeout(() => {
          selected = item;
          window.location.assign(item.href);
        }, 280);
      } else {
        selected = item;
        shortcuts.forEach(node => node.setAttribute("aria-selected", String(node === item)));
        notify("Triple-click: " + item.innerText.trim() + " selected · drag to reposition, Ctrl+wheel to resize");
      }
    });
    item.addEventListener("pointerdown", (event) => {
      if (event.button !== 0 || event.target.closest("button")) return;
      const parentRect = item.parentElement.getBoundingClientRect();
      const rect = item.getBoundingClientRect();
      try { item.setPointerCapture(event.pointerId); } catch (_) {}
      drag = {
        item, pointerId: event.pointerId, startX: event.clientX, startY: event.clientY,
        left: rect.left - parentRect.left + item.parentElement.scrollLeft,
        top: rect.top - parentRect.top + item.parentElement.scrollTop,
        parentRect
      };
      moved = false;
    });
    item.addEventListener("pointermove", (event) => {
      if (!drag || drag.item !== item || drag.pointerId !== event.pointerId) return;
      const dx = event.clientX - drag.startX, dy = event.clientY - drag.startY;
      if (!moved && Math.hypot(dx, dy) < 7) return;
      moved = true;
      item.classList.add("dragging");
      item.style.position = "absolute";
      item.style.width = "80px";
      item.style.left = Math.max(0, drag.left + dx) + "px";
      item.style.top = Math.max(0, drag.top + dy) + "px";
      item.dataset.positioned = "true";
    });
    const finishDrag = (event) => {
      if (!drag || drag.item !== item || drag.pointerId !== event.pointerId) return;
      if (moved) {
        item.classList.remove("dragging");
        persistLayout();
        notify("Desktop shortcut position saved");
      }
      drag = null;
      setTimeout(() => { moved = false; }, 0);
    };
    item.addEventListener("pointerup", finishDrag);
    item.addEventListener("pointercancel", finishDrag);
    item.addEventListener("wheel", (event) => {
      if (!event.ctrlKey) return;
      event.preventDefault();
      const current = Number(getComputedStyle(item).getPropertyValue("--icon-scale")) || 1;
      const next = Math.max(0.65, Math.min(1.8, current + (event.deltaY < 0 ? 0.1 : -0.1)));
      item.style.setProperty("--icon-scale", String(next));
      item.style.transform = "scale(" + next + ")";
      try { localStorage.setItem(scaleKey, String(next)); } catch (_) {}
    }, { passive: false });
    item.addEventListener("keydown", (event) => {
      if (event.key === "Enter") { event.preventDefault(); item.click(); }
    });
  });

  const savedScale = Number((() => { try { return localStorage.getItem(scaleKey); } catch (_) { return null; } })());
  if (Number.isFinite(savedScale) && savedScale >= 0.65 && savedScale <= 1.8) {
    shortcuts.forEach(item => {
      item.style.setProperty("--icon-scale", String(savedScale));
      item.style.transform = "scale(" + savedScale + ")";
    });
  }
  document.addEventListener("keydown", (event) => {
    if (!selected || event.target.matches("input,textarea,select,[contenteditable=true]")) return;
    if (event.key === "+" || event.key === "=" || event.key === "-") {
      event.preventDefault();
      const current = Number(getComputedStyle(selected).getPropertyValue("--icon-scale")) || 1;
      const next = Math.max(0.65, Math.min(1.8, current + (event.key === "-" ? -0.1 : 0.1)));
      selected.style.setProperty("--icon-scale", String(next));
      selected.style.transform = "scale(" + next + ")";
      try { localStorage.setItem(scaleKey, String(next)); } catch (_) {}
    }
  });
})();
