import { renderConsentBanner } from "./consentManager.js";

const LANG_KEY = "atlas_mediterraneo_lang";

function detectLang() {
  try {
    const params = new URLSearchParams(window.location.search);
    const urlLang = (params.get("lang") || "").toLowerCase();
    if (urlLang === "en" || urlLang.startsWith("en-")) return "en";
    if (urlLang === "pt" || urlLang.startsWith("pt-")) return "pt";
  } catch {
    // ignore
  }

  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === "en" || saved === "pt") return saved;
  } catch {
    // ignore
  }

  const nav = (navigator.language || "pt").toLowerCase();
  return nav.startsWith("pt") ? "pt" : "en";
}

function applyPageLanguage(lang) {
  const isEn = lang === "en";
  document.documentElement.lang = isEn ? "en" : "pt-BR";

  const titlePt = document.body.dataset.titlePt;
  const titleEn = document.body.dataset.titleEn;
  if (isEn && titleEn) document.title = titleEn;
  else if (!isEn && titlePt) document.title = titlePt;

  document.querySelectorAll("[data-lang-block]").forEach(el => {
    const target = el.getAttribute("data-lang-block");
    el.classList.toggle("hidden", target !== lang);
  });

  document.querySelectorAll(".lang-btn[data-lang]").forEach(btn => {
    const active = btn.getAttribute("data-lang") === lang;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
}

document.addEventListener("DOMContentLoaded", () => {
  let currentLang = detectLang();
  applyPageLanguage(currentLang);

  document.querySelectorAll(".lang-btn[data-lang]").forEach(btn => {
    btn.addEventListener("click", () => {
      const next = btn.getAttribute("data-lang") === "en" ? "en" : "pt";
      if (next === currentLang) return;
      currentLang = next;
      try {
        localStorage.setItem(LANG_KEY, next);
      } catch {
        // ignore
      }
      try {
        const url = new URL(window.location.href);
        if (url.searchParams.has("lang")) {
          url.searchParams.set("lang", next);
          window.history.replaceState({}, "", url.toString());
        }
      } catch {
        // ignore
      }
      applyPageLanguage(next);
    });
  });

  renderConsentBanner();
});
