// Hier später die vollständige HTTPS-Payhip-Produktadresse eintragen.
const PAYHIP_PRODUCT_URL = "https://payhip.com/b/mHTC3";
if (PAYHIP_PRODUCT_URL) {
  try {
    const url = new URL(PAYHIP_PRODUCT_URL);
    if (url.protocol === "https:" && url.hostname === "payhip.com" && url.pathname.startsWith("/b/")) {
      const button = document.getElementById("epub-buy");
      button.href = url.href;
      button.hidden = false;
      document.getElementById("epub-status").textContent = "Kauf und Download über Payhip.";
    }
  } catch { /* Ohne gültigen Produktlink bleibt der Kauf ausgeblendet. */ }
}
