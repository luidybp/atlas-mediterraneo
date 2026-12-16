import { initAdSlots } from "./adsConfig.js";

const CONSENT_KEY = "atlas_mediterraneo_cookie_consent";
const LANG_KEY = "atlas_mediterraneo_lang";

const BANNER_COPY = {
  pt: {
    text: "Usamos armazenamento local para salvar seu idioma e cache da Wikipédia, e cookies de publicidade (Google AdSense) quando ativos.",
    privacyLink: "Política de Privacidade",
    essentialBtn: "Apenas essenciais",
    acceptBtn: "Aceitar"
  },
  en: {
    text: "We use local storage for language preferences and Wikipedia caching, and advertising cookies (Google AdSense) when enabled.",
    privacyLink: "Privacy Policy",
    essentialBtn: "Essential only",
    acceptBtn: "Accept"
  }
};

function getCurrentLang() {
  try {
    const htmlLang = (document.documentElement.lang || "").toLowerCase();
    if (htmlLang.startsWith("en")) return "en";
    if (htmlLang.startsWith("pt")) return "pt";
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === "en" || saved === "pt") return saved;
  } catch {
    // ignore
  }
  return "pt";
}

export function getSavedConsent() {
  try {
    const val = localStorage.getItem(CONSENT_KEY);
    if (val === "all" || val === "essential") return val;
  } catch {
    // ignore
  }
  return null;
}

function saveConsent(value) {
  try {
    localStorage.setItem(CONSENT_KEY, value);
  } catch {
    // ignore
  }
}

export function renderConsentBanner() {
  const saved = getSavedConsent();
  if (saved) {
    initAdSlots(saved);
    return;
  }

  let banner = document.getElementById("cookie-banner");
  if (!banner) {
    banner = document.createElement("aside");
    banner.id = "cookie-banner";
    banner.className = "cookie-banner";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", "Cookies");
    document.body.appendChild(banner);
  }

  const updateCopy = () => {
    const lang = getCurrentLang();
    const copy = BANNER_COPY[lang] || BANNER_COPY.pt;
    banner.innerHTML = `
      <p class="cookie-banner-text">
        ${copy.text}
        <a href="./privacidade.html">${copy.privacyLink}</a>.
      </p>
      <div class="cookie-banner-actions">
        <button type="button" class="cookie-btn-secondary" data-consent="essential">${copy.essentialBtn}</button>
        <button type="button" class="cookie-btn-primary" data-consent="all">${copy.acceptBtn}</button>
      </div>
    `;

    banner.querySelectorAll("button[data-consent]").forEach(btn => {
      btn.addEventListener("click", () => {
        const choice = btn.getAttribute("data-consent") || "essential";
        saveConsent(choice);
        banner.remove();
        initAdSlots(choice);
      });
    });
  };

  updateCopy();

  // Atualiza texto caso o usuário troque PT <-> EN enquanto o banner estiver visível
  const observer = new MutationObserver(() => {
    if (document.getElementById("cookie-banner")) {
      updateCopy();
    } else {
      observer.disconnect();
    }
  });
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
}
