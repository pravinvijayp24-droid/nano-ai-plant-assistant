/**
 * Nano AI Plant Assistant — Progressive Web App (PWA) Controller
 * - Registers /service-worker.js and handles update prompts cleanly
 * - Captures beforeinstallprompt on Android Chrome / Edge / Desktop Chrome
 * - Shows clear step-by-step installation guide for iPhone Safari & fallback browsers
 * - Displays honest offline notification banner (never fakes offline AI predictions)
 */
(function () {
  let deferredPrompt = null;
  let waitingWorker = null;

  function $(id) {
    return document.getElementById(id);
  }

  function isStandaloneMode() {
    return (
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true
    );
  }

  function isIosDevice() {
    return /iphone|ipad|ipod/i.test(navigator.userAgent || "") && !window.MSStream;
  }

  function updateInstallButtons() {
    const installed = isStandaloneMode();
    document.querySelectorAll("[data-pwa-install]").forEach((btn) => {
      if (installed) {
        btn.style.display = "none";
      } else {
        btn.style.display = "inline-flex";
      }
    });
  }

  function openInstallHelpModal() {
    const modal = $("pwaInstallModal");
    if (!modal) return;
    const iosBlock = $("pwaIosGuide");
    const androidBlock = $("pwaAndroidGuide");
    if (iosBlock && androidBlock) {
      if (isIosDevice()) {
        iosBlock.style.borderColor = "var(--neon)";
        iosBlock.style.background = "rgba(34, 197, 94, 0.14)";
        androidBlock.style.borderColor = "rgba(134, 239, 172, 0.22)";
      } else {
        androidBlock.style.borderColor = "var(--neon)";
        androidBlock.style.background = "rgba(34, 197, 94, 0.14)";
        iosBlock.style.borderColor = "rgba(134, 239, 172, 0.22)";
      }
    }
    modal.classList.add("open");
  }

  async function triggerInstall() {
    if (deferredPrompt) {
      try {
        deferredPrompt.prompt();
        const choice = await deferredPrompt.userChoice;
        if (choice && choice.outcome === "accepted") {
          deferredPrompt = null;
          updateInstallButtons();
        }
      } catch {
        openInstallHelpModal();
      }
      return;
    }
    openInstallHelpModal();
  }

  function updateOfflineBanner() {
    const banner = $("offlineBanner");
    if (!banner) return;
    if (navigator.onLine) {
      banner.classList.remove("visible");
    } else {
      banner.classList.add("visible");
    }
  }

  function showUpdateBanner(worker) {
    waitingWorker = worker;
    const bar = $("pwaUpdateBanner");
    if (bar) bar.classList.add("visible");
  }

  function registerServiceWorker() {
    if (!("serviceWorker" in navigator)) return;
    // Service Workers require HTTPS or localhost/127.0.0.1
    const isSecure =
      window.location.protocol === "https:" ||
      window.location.hostname === "localhost" ||
      window.location.hostname === "127.0.0.1";
    if (!isSecure) return;

    window.addEventListener("load", async () => {
      try {
        const reg = await navigator.serviceWorker.register("/service-worker.js", { scope: "/" });

        if (reg.waiting && navigator.serviceWorker.controller) {
          showUpdateBanner(reg.waiting);
        }

        reg.addEventListener("updatefound", () => {
          const newWorker = reg.installing;
          if (!newWorker) return;
          newWorker.addEventListener("statechange", () => {
            if (newWorker.state === "installed" && navigator.serviceWorker.controller) {
              showUpdateBanner(newWorker);
            }
          });
        });

        let refreshing = false;
        navigator.serviceWorker.addEventListener("controllerchange", () => {
          if (refreshing) return;
          refreshing = true;
          window.location.reload();
        });
      } catch (err) {
        console.warn("[PWA] Service worker registration skipped:", err);
      }
    });
  }

  function init() {
    updateInstallButtons();
    updateOfflineBanner();

    window.addEventListener("online", updateOfflineBanner);
    window.addEventListener("offline", updateOfflineBanner);

    window.addEventListener("beforeinstallprompt", (evt) => {
      evt.preventDefault();
      deferredPrompt = evt;
      updateInstallButtons();
    });

    window.addEventListener("appinstalled", () => {
      deferredPrompt = null;
      document.querySelectorAll("[data-pwa-install]").forEach((btn) => {
        btn.style.display = "none";
      });
      const modal = $("pwaInstallModal");
      if (modal) modal.classList.remove("open");
    });

    document.querySelectorAll("[data-pwa-install]").forEach((btn) => {
      btn.addEventListener("click", triggerInstall);
    });

    $("closePwaInstallModal")?.addEventListener("click", () => {
      $("pwaInstallModal")?.classList.remove("open");
    });
    $("pwaInstallModal")?.addEventListener("click", (e) => {
      if (e.target === $("pwaInstallModal")) {
        $("pwaInstallModal").classList.remove("open");
      }
    });
    $("pwaApplyUpdateBtn")?.addEventListener("click", () => {
      if (waitingWorker) {
        waitingWorker.postMessage({ type: "SKIP_WAITING" });
      } else {
        window.location.reload();
      }
    });
    $("pwaDismissUpdateBtn")?.addEventListener("click", () => {
      $("pwaUpdateBanner")?.classList.remove("visible");
    });

    registerServiceWorker();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
