/**
 * Configuração centralizada do Google AdSense para o Atlas Mediterrâneo.
 *
 * Como ativar após criar sua conta no Google AdSense:
 * 1. Preencha `publisherId` com o seu ID real (ex.: "ca-pub-1234567890123456").
 * 2. Preencha os IDs dos blocos de anúncio criados no painel do AdSense em `slots`.
 * 3. Atualize também o arquivo `ads.txt` na raiz do site com o mesmo Publisher ID.
 *
 * Enquanto `publisherId` estiver vazio, os contêineres de anúncio ficam ocultos
 * automaticamente (evitando espaços vazios durante a revisão do AdSense).
 */
export const ADS_CONFIG = {
  publisherId: "",
  slots: {
    inspectorFooter: "",
    mapFooterBanner: "",
    articleTop: "",
    articleMid: "",
    articleFooter: ""
  }
};

let adsScriptLoaded = false;

export function initAdSlots(consentMode = "essential") {
  const containers = document.querySelectorAll("[data-ad-slot]");
  const pubId = (ADS_CONFIG.publisherId || "").trim();

  if (!pubId) {
    containers.forEach(el => {
      el.classList.add("hidden");
    });
    return;
  }

  // Carrega o script oficial do Google AdSense uma única vez
  if (!adsScriptLoaded && !document.querySelector('script[src*="adsbygoogle.js"]')) {
    const script = document.createElement("script");
    script.async = true;
    script.src = `https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${encodeURIComponent(pubId)}`;
    script.crossOrigin = "anonymous";
    document.head.appendChild(script);
    adsScriptLoaded = true;
  }

  // Modo não-personalizado quando o usuário opta por "Apenas essenciais" (LGPD/GDPR)
  if (consentMode !== "all") {
    window.adsbygoogle = window.adsbygoogle || [];
    window.adsbygoogle.requestNonPersonalizedAds = 1;
  }

  containers.forEach(container => {
    const slotKey = container.getAttribute("data-ad-slot");
    const slotId = (ADS_CONFIG.slots[slotKey] || "").trim();
    if (!slotId) {
      container.classList.add("hidden");
      return;
    }

    if (container.dataset.adInitialized === "true") return;
    container.dataset.adInitialized = "true";
    container.classList.remove("hidden");

    const ins = document.createElement("ins");
    ins.className = "adsbygoogle";
    ins.style.display = "block";
    ins.setAttribute("data-ad-client", pubId);
    ins.setAttribute("data-ad-slot", slotId);
    ins.setAttribute("data-ad-format", "auto");
    ins.setAttribute("data-full-width-responsive", "true");
    container.appendChild(ins);

    try {
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    } catch {
      // Ignora erro caso bloqueador de anúncios esteja ativo no navegador
    }
  });
}
