/**
 * Leonida Syndicate Lab — Progressive Enhancement Engine
 * 1. Interactive Tri-Mode Tabs (Desktop GUI | Windows Admin Center Web | PowerShell CLI | Show All 3)
 * 2. Persistent Mission Progress HUD (localStorage) across Chapters 00–15
 */
(function () {
  "use strict";

  const STORAGE_PROGRESS_KEY = "leonida_ws2025_completed_missions";
  const STORAGE_MODE_KEY = "leonida_ws2025_preferred_mode";
  const TOTAL_MISSIONS = 16; // Chapters 00 through 15

  function getCompletedMissions() {
    try {
      const raw = localStorage.getItem(STORAGE_PROGRESS_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (_) {
      return [];
    }
  }

  function saveCompletedMissions(list) {
    try {
      localStorage.setItem(STORAGE_PROGRESS_KEY, JSON.stringify(list));
    } catch (_) {}
  }

  function detectCurrentMissionId() {
    const match = window.location.pathname.match(/\/(\d{2}-[a-z0-9-]+)\/?/i);
    return match ? match[1].toLowerCase() : null;
  }

  function initMissionProgressHUD() {
    const sidebar = document.querySelector(".side-bar");
    if (sidebar) {
      const nav = sidebar.querySelector(".site-nav");
      const hud = document.createElement("div");
      hud.className = "leonida-hud";
      hud.innerHTML =
        '<div class="leonida-hud-header">' +
        '<span>🌴 Syndicate Rank</span>' +
        '<span id="leonida-hud-count">0 / ' + TOTAL_MISSIONS + "</span>" +
        "</div>" +
        '<div class="leonida-hud-bar"><div class="leonida-hud-fill" id="leonida-hud-fill"></div></div>';
      if (nav) {
        sidebar.insertBefore(hud, nav);
      } else {
        sidebar.appendChild(hud);
      }
    }

    function refreshHUD() {
      const completed = getCompletedMissions();
      const countEl = document.getElementById("leonida-hud-count");
      const fillEl = document.getElementById("leonida-hud-fill");
      const pct = Math.min(100, Math.round((completed.length / TOTAL_MISSIONS) * 100));
      if (countEl) countEl.textContent = completed.length + " / " + TOTAL_MISSIONS + " (" + pct + "%)";
      if (fillEl) fillEl.style.width = pct + "%";
    }

    const missionId = detectCurrentMissionId();
    const mainHeading = document.querySelector(".main-content h1");
    if (missionId && mainHeading) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "leonida-mission-toggle";

      function syncBtn() {
        const done = getCompletedMissions().includes(missionId);
        btn.classList.toggle("completed", done);
        btn.textContent = done
          ? "✅ Mission Passed — Saved to Syndicate Dossier"
          : "🎯 Mark Mission Complete";
      }

      btn.addEventListener("click", function () {
        const list = getCompletedMissions();
        const idx = list.indexOf(missionId);
        if (idx >= 0) {
          list.splice(idx, 1);
        } else {
          list.push(missionId);
        }
        saveCompletedMissions(list);
        syncBtn();
        refreshHUD();
      });

      mainHeading.insertAdjacentElement("afterend", btn);
      syncBtn();
    }

    refreshHUD();
  }

  function detectModeFromDetails(detailsEl) {
    const explicit = detailsEl.getAttribute("data-mode");
    if (explicit) return explicit;
    const summaryText = (detailsEl.querySelector("summary")?.textContent || "").toLowerCase();
    if (summaryText.includes("desktop") || summaryText.includes("mode a") || summaryText.includes("gui")) {
      return "desktop";
    }
    if (summaryText.includes("windows admin center") || summaryText.includes("wac") || summaryText.includes("mode b")) {
      return "wac";
    }
    if (summaryText.includes("powershell") || summaryText.includes("cli") || summaryText.includes("mode c")) {
      return "powershell";
    }
    return null;
  }

  function initTriModeTabs() {
    const allDetails = Array.from(document.querySelectorAll(".main-content details"));
    const tagged = allDetails
      .map(function (el) {
        const mode = detectModeFromDetails(el);
        if (mode) el.setAttribute("data-leonida-mode", mode);
        return { el: el, mode: mode };
      })
      .filter(function (item) {
        return item.mode !== null;
      });

    if (tagged.length === 0) return;

    // Group consecutive mode <details> elements into Tri-Mode exercise sets
    const groups = [];
    let currentGroup = [];

    for (let i = 0; i < tagged.length; i++) {
      const item = tagged[i];
      if (currentGroup.length === 0) {
        currentGroup.push(item);
      } else {
        const prevEl = currentGroup[currentGroup.length - 1].el;
        let sibling = prevEl.nextElementSibling;
        while (sibling && sibling.tagName === "BR") {
          sibling = sibling.nextElementSibling;
        }
        if (sibling === item.el) {
          currentGroup.push(item);
        } else {
          if (currentGroup.length >= 2) groups.push(currentGroup);
          currentGroup = [item];
        }
      }
    }
    if (currentGroup.length >= 2) groups.push(currentGroup);

    const savedMode = localStorage.getItem(STORAGE_MODE_KEY) || "all";

    const barControllers = [];
    groups.forEach(function (group) {
      const bar = document.createElement("div");
      bar.className = "leonida-trimode-bar";
      const modes = [
        { id: "desktop", label: "🖥️ Desktop GUI" },
        { id: "wac", label: "🌐 Windows Admin Center Web" },
        { id: "powershell", label: "⚡ PowerShell & CLI" },
        { id: "all", label: "🔀 Compare All 3" }
      ];

      function applyMode(selectedMode) {
        bar.querySelectorAll(".leonida-trimode-btn").forEach(function (b) {
          b.classList.toggle("active", b.getAttribute("data-target") === selectedMode);
        });
        group.forEach(function (item) {
          if (selectedMode === "all") {
            item.el.style.display = "";
            item.el.open = true;
          } else if (item.mode === selectedMode) {
            item.el.style.display = "";
            item.el.open = true;
          } else {
            item.el.style.display = "none";
            item.el.open = false;
          }
        });
      }

      modes.forEach(function (m) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "leonida-trimode-btn";
        btn.setAttribute("data-target", m.id);
        btn.textContent = m.label;
        btn.addEventListener("click", function () {
          try {
            localStorage.setItem(STORAGE_MODE_KEY, m.id);
          } catch (_) {}
          barControllers.forEach(function (fn) {
            fn(m.id);
          });
        });
        bar.appendChild(btn);
      });

      group[0].el.insertAdjacentElement("beforebegin", bar);
      barControllers.push(applyMode);
      applyMode(savedMode);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMissionProgressHUD();
    initTriModeTabs();
  });
})();
