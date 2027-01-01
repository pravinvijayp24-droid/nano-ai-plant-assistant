/**
 * Nano AI Plant Assistant — Main SPA Application Logic
 * Strict AI honesty: zero fake predictions, zero fake confidence scores.
 */
(function () {
  const state = {
    currentPage: "home",
    selectedFile: null,
    selectedPreviewUrl: "",
    modelStatus: null,
    backendOnline: false,
    user: null,
    authMode: "login",
    plantsCache: [],
    plantCategory: "All",
    historyFilter: "all",
    medCategory: "All",
    regionsCache: [],
    cameraStream: null,
    lastReport: null,
    sensorsCache: null,
  };

  const ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp"];
  const MAX_BYTES = 10 * 1024 * 1024;

  // ---------- Helpers ----------
  function $(id) { return document.getElementById(id); }

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatDate(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
  }

  function showToast(msg, type = "info") {
    const wrap = $("toastWrap");
    if (!wrap) return;
    const el = document.createElement("div");
    el.className = `toast ${type === "error" ? "error" : type === "amber" ? "amber" : ""}`;
    el.textContent = msg;
    wrap.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 260);
    }, 3600);
  }

  function setRingOffset(circleId, ratio) {
    const el = $(circleId);
    if (!el) return;
    const circumference = 138.2;
    const clamped = Math.max(0, Math.min(1, ratio));
    el.style.strokeDashoffset = String(circumference * (1 - clamped));
  }

  // ---------- Navigation ----------
  function navigateTo(pageName) {
    const target = $(`page-${pageName}`) ? pageName : "home";
    state.currentPage = target;

    document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
    $(`page-${target}`).classList.add("active");

    document.querySelectorAll(".nav-link").forEach((link) => {
      link.classList.toggle("active", link.dataset.nav === target);
    });

    $("navLinks").classList.remove("open");
    if (window.location.hash !== `#${target}`) {
      history.replaceState(null, "", `#${target}`);
    }
    window.scrollTo({ top: 0, behavior: "smooth" });

    if (target === "home") loadDashboardStats();
    if (target === "scan") renderModelStatusStrip();
    if (target === "library") loadPlantLibrary();
    if (target === "history") loadHistory();
    if (target === "medicines") loadMedicines();
    if (target === "map") loadDiseaseMap();
    if (target === "sensors") loadSensors();
  }

  // ---------- Health & Model Status ----------
  async function checkBackendHealth() {
    const pill = $("systemStatusPill");
    const txt = $("systemStatusText");
    try {
      const data = await NanoAPI.health();
      state.backendOnline = true;
      state.modelStatus = data.model;

      if (data.model && data.model.model_loaded) {
        pill.className = "status-pill";
        txt.textContent = "AI System Online";
      } else {
        pill.className = "status-pill amber";
        txt.textContent = "API Online · No Model";
      }
    } catch {
      state.backendOnline = false;
      state.modelStatus = null;
      pill.className = "status-pill offline";
      txt.textContent = "Backend Offline";
    }
    renderModelStatusStrip();
  }

  function renderModelStatusStrip() {
    const badgeWrap = $("scannerModelBadge");
    const bannerWrap = $("modelStatusBanner");
    if (!badgeWrap || !bannerWrap) return;

    if (!state.backendOnline) {
      badgeWrap.innerHTML = `<span class="badge badge-red">Backend Disconnected</span>`;
      bannerWrap.innerHTML = `
        <div class="alert-banner alert-red">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0;"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>
          <div><strong>Backend Not Running:</strong> Start the Python FastAPI server (<code>py -3.13 -m uvicorn app:app --host 127.0.0.1 --port 8080</code> inside <code>backend/</code>) or double-click <code>start_windows.bat</code>.</div>
        </div>
      `;
      return;
    }

    const m = state.modelStatus || {};
    if (m.model_loaded) {
      const engineLabel = m.engine === "gemini+onnx"
        ? "Gemini Vision + 2-Stage ONNX"
        : m.engine === "gemini"
        ? "Google Gemini Vision API"
        : m.leaf_gate_loaded
        ? `2-Stage AI Gate + ${m.num_classes} Classes`
        : `MobileNetV2 ONNX · ${m.num_classes} Classes`;
      badgeWrap.innerHTML = `<span class="badge badge-green">AI Ready · ${escapeHtml(engineLabel)}</span>`;
      bannerWrap.innerHTML = `
        <div class="alert-banner alert-green">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" style="flex-shrink:0;"><path d="M20 6L9 17l-5-5"/></svg>
          <div><strong>2-Stage Real AI Active:</strong> First checks that your photo is a genuine plant leaf (rejects human faces, white paper, screens &amp; objects with <strong>zero medicines</strong>). Then runs <code>${escapeHtml(m.model_file || "plant_disease_model.onnx")}</code> (threshold ${Math.round((m.confidence_threshold || 0.40) * 100)}%) across 14 supported crops: Apple, Blueberry, Cherry, Corn, Grape, Orange, Peach, Bell Pepper, Potato, Raspberry, Soybean, Squash, Strawberry &amp; Tomato.</div>
        </div>
      `;
    } else {
      badgeWrap.innerHTML = `<span class="badge badge-amber">Awaiting Trained Model</span>`;
      bannerWrap.innerHTML = `
        <div class="alert-banner alert-amber">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0;"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><path d="M12 9v4M12 17h.01"/></svg>
          <div>
            <strong>Honest AI Status — No Trained Model Loaded Yet:</strong> Uploading a leaf will run <strong>real server-side image quality diagnostics</strong> (resolution, sharpness, lighting, green/yellow/brown tissue ratio) and save to SQLite history, but will <strong>never invent a fake disease name or confidence %</strong>. See <code>backend/MODEL_SETUP_GUIDE.md</code> to train or place <code>plant_disease_model.keras</code> in <code>backend/models/</code>.
          </div>
        </div>
      `;
    }
  }

  // ---------- Dashboard Stats & Activity ----------
  async function loadDashboardStats() {
    const actList = $("recentActivityList");
    try {
      const s = await NanoAPI.stats();
      $("statTotalScans").textContent = s.total_scans;
      $("statPlantCategories").textContent = s.supported_model_classes || 38;
      $("statSuccessful").textContent = s.successful_predictions;
      $("statHealthyDiseased").textContent = `${s.healthy_count}/${s.diseased_count}`;

      setRingOffset("ringScans", Math.min(s.total_scans / 20, 1));
      setRingOffset("ringClasses", 0.85);
      setRingOffset("ringSuccess", s.total_scans ? s.successful_predictions / s.total_scans : 0);
      setRingOffset("ringHD", s.total_scans ? (s.healthy_count + s.diseased_count) / s.total_scans : 0);

      if (!s.recent_activity || !s.recent_activity.length) {
        actList.innerHTML = `<li class="activity-item"><span class="act-detail">No scans recorded yet. Upload a leaf image to start!</span><span class="act-time">SQLite ready</span></li>`;
      } else {
        actList.innerHTML = s.recent_activity
          .map((a) => {
            const shortTime = formatDate(a.created_at).split(",").pop() || "";
            return `<li class="activity-item"><span class="act-detail"><strong>${escapeHtml(a.action)}:</strong> ${escapeHtml(a.detail)}</span><span class="act-time">${escapeHtml(shortTime)}</span></li>`;
          })
          .join("");
      }
    } catch {
      actList.innerHTML = `<li class="activity-item"><span class="act-detail">Start the FastAPI backend to load live SQLite stats &amp; activity.</span><span class="act-time">offline</span></li>`;
    }
  }

  // ---------- File Selection & Preview ----------
  function validateAndSetFile(file, alsoShowOnHero = true) {
    if (!file) return false;
    if (!ALLOWED_TYPES.includes(file.type)) {
      showToast("Unsupported format. Please select a JPG, JPEG, PNG, or WEBP leaf image.", "error");
      return false;
    }
    if (file.size > MAX_BYTES) {
      showToast("Image exceeds the 10 MB size limit.", "error");
      return false;
    }

    if (state.selectedPreviewUrl) URL.revokeObjectURL(state.selectedPreviewUrl);
    state.selectedFile = file;
    state.selectedPreviewUrl = URL.createObjectURL(file);

    // Update Scanner Dropzone
    const dz = $("scanDropzone");
    const preview = $("scanPreviewImg");
    preview.src = state.selectedPreviewUrl;
    dz.classList.add("has-image");
    $("fileInfoRow").style.display = "flex";
    $("selectedFileName").textContent = `${file.name} (${(file.size / 1024).toFixed(0)} KB)`;
    $("analyseBtn").disabled = false;

    // Mirror onto Hero Scanner
    if (alsoShowOnHero) {
      const hImg = $("heroPreviewImg");
      const hSvg = $("heroDefaultLeafSvg");
      if (hImg && hSvg) {
        hImg.src = state.selectedPreviewUrl;
        hImg.style.display = "block";
        hSvg.style.display = "none";
      }
    }
    return true;
  }

  function clearSelectedFile() {
    if (state.selectedPreviewUrl) URL.revokeObjectURL(state.selectedPreviewUrl);
    state.selectedFile = null;
    state.selectedPreviewUrl = "";
    $("scanDropzone").classList.remove("has-image", "scanning");
    $("scanPreviewImg").removeAttribute("src");
    $("scanFileInput").value = "";
    $("heroFileInput").value = "";
    $("fileInfoRow").style.display = "none";
    $("analyseBtn").disabled = true;

    const hImg = $("heroPreviewImg");
    const hSvg = $("heroDefaultLeafSvg");
    if (hImg && hSvg) {
      hImg.style.display = "none";
      hSvg.style.display = "block";
    }
  }

  // ---------- Camera Capture ----------
  async function openCamera() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $("scanCameraFallbackInput").click();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } },
        audio: false,
      });
      state.cameraStream = stream;
      $("cameraVideo").srcObject = stream;
      $("cameraModal").classList.add("open");
    } catch {
      showToast("Camera access unavailable — opening file picker instead.", "amber");
      $("scanCameraFallbackInput").click();
    }
  }

  function closeCamera() {
    if (state.cameraStream) {
      state.cameraStream.getTracks().forEach((t) => t.stop());
      state.cameraStream = null;
    }
    $("cameraVideo").srcObject = null;
    $("cameraModal").classList.remove("open");
  }

  function captureFromCamera() {
    const video = $("cameraVideo");
    const canvas = $("cameraCanvas");
    if (!video.videoWidth) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const file = new File([blob], `camera_leaf_${Date.now()}.jpg`, { type: "image/jpeg" });
        validateAndSetFile(file);
        closeCamera();
        showToast("Leaf photo captured! Click ANALYSE WITH AI.");
      },
      "image/jpeg",
      0.92
    );
  }

  // ---------- AI Prediction Call & A–G Result Renderer ----------
  async function runAiAnalysis() {
    if (!state.selectedFile) {
      showToast("Please upload or capture a leaf photo first.", "amber");
      return;
    }

    const btn = $("analyseBtn");
    const dz = $("scanDropzone");
    const progWrap = $("scanProgressWrap");
    const progFill = $("scanProgressFill");
    const statusLbl = $("scanStatusLabel");
    const pctLbl = $("scanPercentLabel");

    btn.disabled = true;
    dz.classList.add("scanning");
    progWrap.classList.add("visible");
    progFill.style.width = "10%";
    statusLbl.textContent = "Uploading leaf image...";
    pctLbl.textContent = "10%";

    try {
      const report = await NanoAPI.predict(state.selectedFile, (pct, msg) => {
        progFill.style.width = `${pct}%`;
        statusLbl.textContent = msg;
        pctLbl.textContent = `${pct}%`;
      });
      progFill.style.width = "100%";
      statusLbl.textContent = "Analysis complete";
      pctLbl.textContent = "100%";

      state.lastReport = report;
      $("scanResultContainer").innerHTML = renderReportHtml(report);
      attachReportActions(report);
      loadDashboardStats();

      if (report.model_loaded) {
        const msg =
          report.status === "not_a_leaf"
            ? report.title || "Not a plant leaf — please scan properly."
            : report.status === "visual_screening"
            ? `Visual check saved: ${report.disease_name}`
            : report.status === "uncertain"
            ? "Result uncertain — please inspect framing recommendations."
            : `Analysis saved: ${report.plant_name} (${report.confidence}%)`;
        showToast(
          msg,
          report.status === "not_a_leaf" ? "error" : report.status === "success" ? "info" : "amber"
        );
      } else {
        showToast("Image quality checked & saved. No AI model loaded yet.", "amber");
      }
    } catch (err) {
      showToast(err.message, "error");
      $("scanResultContainer").innerHTML = `
        <div class="alert-banner alert-red" style="margin:0;">
          <div>
            <strong>Analysis Failed</strong><br/>
            ${escapeHtml(err.message)}
          </div>
        </div>
      `;
    } finally {
      btn.disabled = false;
      dz.classList.remove("scanning");
      setTimeout(() => progWrap.classList.remove("visible"), 1200);
    }
  }

  function renderQualitySection(q) {
    if (!q) return "";
    const warns = (q.quality_warnings || [])
      .map((w) => `<li>${escapeHtml(w)}</li>`)
      .join("");
    return `
      <div class="result-box full">
        <h4>Real Image Quality Diagnostics (Pillow / NumPy — Not a Disease Diagnosis)</h4>
        <div class="quality-grid">
          <div class="metric-chip"><strong>${escapeHtml(q.width)}&times;${escapeHtml(q.height)}</strong><span>Resolution (${escapeHtml(q.format)})</span></div>
          <div class="metric-chip"><strong>${escapeHtml(q.quality_status)}</strong><span>Overall Framing</span></div>
          <div class="metric-chip"><strong>${escapeHtml(q.sharpness_index)}</strong><span>Sharpness Index</span></div>
          <div class="metric-chip"><strong>${escapeHtml(q.green_pixel_pct)}%</strong><span>Green Tissue Ratio</span></div>
          <div class="metric-chip"><strong>${escapeHtml(q.yellow_pixel_pct)}%</strong><span>Yellow Pixel Ratio</span></div>
          <div class="metric-chip"><strong>${escapeHtml(q.brown_pixel_pct)}%</strong><span>Brown Pixel Ratio</span></div>
        </div>
        ${warns ? `<ul class="result-list" style="margin-top:12px;">${warns}</ul>` : `<p style="font-size:0.82rem; color:#bbf7d0; margin-top:10px;">Lighting, sharpness, and leaf framing appear suitable for AI inference.</p>`}
      </div>
    `;
  }

  function renderReportHtml(r) {
    const imgUrl = NanoAPI.resolveImageUrl(r.image_url);
    const listHtml = (arr) => (arr || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("");

    // Honest Model Unavailable view
    if (!r.model_loaded || r.status === "model_unavailable") {
      return `
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:16px;">
          <div>
            <span class="badge badge-amber">Model Not Loaded · Honest Diagnostics</span>
            <h3 style="margin-top:6px;">No Disease Prediction Generated</h3>
          </div>
          <button class="btn btn-secondary btn-sm" type="button" id="printReportBtn">Print Quality Sheet</button>
        </div>
        <div class="alert-banner alert-amber">
          <div>
            <strong>Why no disease name is shown:</strong> ${escapeHtml(r.message)}
            <br/><small style="opacity:0.85;">${escapeHtml(r.setup_hint || "")}</small>
          </div>
        </div>
        <div class="result-grid">
          ${renderQualitySection(r.image_quality)}
          <div class="result-box full">
            <h4>Next Steps to Enable Real AI Disease Detection</h4>
            <ul class="result-list">${listHtml(r.action_plan)}</ul>
          </div>
        </div>
      `;
    }

    // Stage-1 Rejection: Human face, white paper, screen, wall, or non-plant object
    if (r.status === "not_a_leaf" || r.is_leaf === false) {
      return `
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:14px;">
          <div style="display:flex; align-items:center; gap:12px;">
            ${imgUrl ? `<img src="${escapeHtml(imgUrl)}" alt="Rejected image" style="width:62px; height:62px; object-fit:cover; border-radius:12px; border:2px solid rgba(239,68,68,0.65);"/>` : ""}
            <div>
              <span class="badge badge-red">Not a Plant Leaf</span>
              <h3 style="margin-top:4px;">${escapeHtml(r.title || "Please Scan Properly")}</h3>
            </div>
          </div>
          <button class="btn btn-primary btn-sm" type="button" id="rescanBtn">Scan a Leaf Again</button>
        </div>
        <div class="alert-banner alert-red">
          <div>
            <strong>No Disease Diagnosis &amp; No Medicine Given:</strong><br/>
            ${escapeHtml(r.message || "This image does not appear to be a valid plant leaf.")}
          </div>
        </div>
        <div class="result-grid">
          <div class="result-box full">
            <h4>How to Scan a Leaf Properly</h4>
            <ul class="result-list">${listHtml(r.action_plan)}</ul>
          </div>
          ${renderQualitySection(r.image_quality)}
        </div>
      `;
    }

    // Real model result (Healthy, Diseased, Visual Screening, or Uncertain)
    const isUncertain = r.status === "uncertain";
    const isVisual = r.status === "visual_screening";
    const isHealthy = Boolean(r.is_healthy);
    const badgeClass = isVisual
      ? "badge-amber"
      : isUncertain
      ? "badge-amber"
      : isHealthy
      ? "badge-green"
      : "badge-red";
    const isHighConf = (r.confidence || 0) >= 75;
    const badgeLabel = isVisual
      ? "Preliminary Visual Leaf Screening"
      : isUncertain
      ? "Unable to Confirm"
      : isHealthy
      ? "Healthy"
      : isHighConf
      ? "Possible Disease Detected"
      : "Preliminary Match (Verify Visually)";

    if (isUncertain) {
      const simList = (r.top_predictions || [])
        .slice(0, 3)
        .map(
          (p) => `
          <div style="margin-bottom:8px;">
            <div style="display:flex; justify-content:space-between; font-size:0.78rem; color:var(--text-muted); margin-bottom:3px;">
              <span>${escapeHtml(p.plant_name)} — ${escapeHtml(p.disease_name)}</span>
              <span>${escapeHtml(p.confidence)}%</span>
            </div>
            <div style="height:5px; border-radius:99px; background:rgba(255,255,255,0.08); overflow:hidden;">
              <div style="width:${Math.min(100, p.confidence)}%; height:100%; background:#f59e0b; opacity:0.65;"></div>
            </div>
          </div>`
        )
        .join("");

      return `
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:14px;">
          <div style="display:flex; align-items:center; gap:12px;">
            ${imgUrl ? `<img src="${escapeHtml(imgUrl)}" alt="Unconfirmed leaf" style="width:62px; height:62px; object-fit:cover; border-radius:12px; border:2px solid rgba(245,158,11,0.65);"/>` : ""}
            <div>
              <span class="badge badge-amber">Unconfirmed · No Medicine Given</span>
              <h3 style="margin-top:4px;">Unable to Confirm Reliably &mdash; Please Scan Properly</h3>
            </div>
          </div>
          <button class="btn btn-primary btn-sm" type="button" id="rescanBtn">Scan Again</button>
        </div>
        <div class="alert-banner alert-amber">
          <div>
            <strong>Why no disease name or medicine is shown:</strong>
            <ul class="result-list" style="margin-top:6px;">${listHtml(r.uncertain_reasons)}</ul>
            <p style="margin-top:8px; font-size:0.82rem;"><strong>Safety:</strong> ${escapeHtml(r.medicines_note || "No medicine is recommended until reliably confirmed.")}</p>
          </div>
        </div>
        <div class="result-grid">
          <div class="result-box full">
            <h4>How to Get an Accurate Scan</h4>
            <ul class="result-list">${listHtml(r.action_plan)}</ul>
          </div>
          <div class="result-box full">
            <h4>Supported Built-In Crop Species (14 Crops / 38 Classes)</h4>
            <p style="font-size:0.84rem; color:var(--text-secondary);">Apple, Blueberry, Cherry, Corn (Maize), Grape, Orange, Peach, Bell Pepper, Potato, Raspberry, Soybean, Squash, Strawberry, and Tomato. For other plants (e.g., Tulsi, Neem, Banana, Mango, Rice, Hibiscus), add a free <code>GEMINI_API_KEY</code> in Render environment settings.</p>
          </div>
          ${simList ? `<div class="result-box full"><h4>Low-Confidence Visual Similarity (NOT a Diagnosis)</h4>${simList}</div>` : ""}
          ${renderQualitySection(r.image_quality)}
        </div>
      `;
    }

    const topPredsHtml = isVisual
      ? ""
      : (r.top_predictions || [])
          .slice(0, 4)
          .map(
            (p) => `
            <div style="margin-bottom:8px;">
              <div style="display:flex; justify-content:space-between; font-size:0.8rem; margin-bottom:3px;">
                <span>${escapeHtml(p.plant_name)} — ${escapeHtml(p.disease_name)}</span>
                <strong>${escapeHtml(p.confidence)}%</strong>
              </div>
              <div style="height:6px; border-radius:99px; background:rgba(255,255,255,0.08); overflow:hidden;">
                <div style="width:${Math.min(100, p.confidence)}%; height:100%; background:${p.is_healthy ? "#4ade80" : "#f59e0b"};"></div>
              </div>
            </div>`
          )
          .join("");

    const uncertainNote = isUncertain
      ? `<div class="alert-banner alert-amber"><div><strong>Low Confidence / Ambiguous Image:</strong><ul class="result-list" style="margin-top:6px;">${listHtml(r.uncertain_reasons)}</ul></div></div>`
      : "";

    const medsHtml = (r.recommended_medicines || []).length
      ? `<div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:10px; margin-top:12px;">
          ${(r.recommended_medicines || [])
            .map(
              (m) => `
              <div style="padding:11px 12px; border-radius:12px; background:rgba(16,185,129,0.08); border:1px solid rgba(74,222,128,0.28);">
                <span class="badge badge-green" style="margin-bottom:5px;">${escapeHtml(m.category)}</span>
                <div style="font-size:0.86rem; font-weight:700; color:#fff;">${escapeHtml(m.name)}</div>
                <div style="font-size:0.75rem; color:var(--text-secondary); margin-top:3px;"><strong>Active:</strong> ${escapeHtml(m.active_ingredient)}</div>
                <div style="font-size:0.72rem; color:#fde68a; margin-top:4px;">${escapeHtml(m.precautions)}</div>
              </div>`
            )
            .join("")}
        </div>`
      : "";

    const refs = r.online_references || {};
    const refLinksHtml = (refs.search_links || [])
      .map(
        (lnk) => `<a href="${escapeHtml(lnk.url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">${escapeHtml(lnk.label)} &nearr;</a>`
      )
      .join("");
    const onlineSectionHtml = refLinksHtml || refs.wikipedia_summary
      ? `<div class="result-box full">
          <h4>Online Disease &amp; Medicine References (Google / ICAR / TNAU / Wikipedia)</h4>
          ${refs.wikipedia_summary ? `<p style="font-size:0.84rem; color:var(--text-secondary); margin-bottom:10px;">${escapeHtml(refs.wikipedia_summary)} ${refs.wikipedia_url ? `<a href="${escapeHtml(refs.wikipedia_url)}" target="_blank" rel="noopener noreferrer" style="color:var(--neon); text-decoration:underline;">Read more</a>` : ""}</p>` : ""}
          <div style="display:flex; flex-wrap:wrap; gap:8px;">${refLinksHtml}</div>
        </div>`
      : "";

    return `
      <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:14px;">
        <div style="display:flex; align-items:center; gap:12px;">
          ${imgUrl ? `<img src="${escapeHtml(imgUrl)}" alt="Scanned leaf" style="width:62px; height:62px; object-fit:cover; border-radius:12px; border:1px solid rgba(134,239,172,0.35);"/>` : ""}
          <div>
            <span class="badge ${badgeClass}">${badgeLabel}</span>
            <h3 style="margin-top:4px;">${escapeHtml(r.plant_name)} &mdash; ${escapeHtml(r.disease_name)}</h3>
          </div>
        </div>
        <button class="btn btn-secondary btn-sm" type="button" id="printReportBtn">Print Diagnosis Report</button>
      </div>

      <div class="alert-banner alert-teal" style="font-size:0.8rem;">
        <div><strong>AI Screening Notice:</strong> ${escapeHtml(r.disclaimer)} ${r.model_info && r.model_info.architecture ? `<br/><small style="opacity:0.85;">Engine: ${escapeHtml(r.model_info.architecture)}</small>` : ""}</div>
      </div>

      ${uncertainNote}

      <div class="result-grid">
        <div class="result-box">
          <h4>A. Plant Identification</h4>
          <p style="font-size:0.95rem; font-weight:700; color:#fff;">${escapeHtml(r.plant_name)}</p>
          <p style="font-size:0.78rem; color:var(--text-muted); margin-top:4px;">Model class: <code>${escapeHtml(r.raw_label || "")}</code></p>
        </div>

        <div class="result-box">
          <h4>B. ${isVisual ? "Visual Tissue Screening" : "Disease Detection &amp; Confidence"}</h4>
          <p style="font-size:0.95rem; font-weight:700; color:#fff;">${escapeHtml(r.disease_name)}</p>
          ${isVisual
            ? `<small style="color:#fde68a; font-size:0.75rem;">Based strictly on measured leaf green / yellow / brown pixels (not a species-confirmed label).</small>`
            : `<div style="display:flex; align-items:center; gap:10px; margin-top:8px;">
                <div style="flex:1; height:8px; border-radius:99px; background:rgba(255,255,255,0.1); overflow:hidden;">
                  <div style="width:${Math.min(100, r.confidence || 0)}%; height:100%; background:${isUncertain ? "#f59e0b" : isHealthy ? "#4ade80" : "#ef4444"};"></div>
                </div>
                <strong>${escapeHtml(r.confidence)}%</strong>
              </div>
              <small style="color:var(--text-muted); font-size:0.72rem;">Threshold: ${escapeHtml(r.confidence_threshold || 45)}%</small>`
          }
        </div>

        <div class="result-box full">
          <h4>C. What Is Affected &amp; Crop Impact</h4>
          <p style="font-size:0.86rem; color:var(--text-secondary); margin-bottom:6px;"><strong>Affected Parts:</strong> ${escapeHtml(r.affected_parts)}</p>
          <p style="font-size:0.86rem; color:var(--text-secondary);"><strong>Impact:</strong> ${escapeHtml(r.impact)}</p>
        </div>

        <div class="result-box">
          <h4>D. Visible Symptoms</h4>
          <ul class="result-list">${listHtml(r.symptoms)}</ul>
        </div>

        <div class="result-box">
          <h4>E. How to Protect &amp; Prevent</h4>
          <ul class="result-list">${listHtml(r.prevention)}</ul>
        </div>

        <div class="result-box full">
          <h4>F. Recommended Medicines &amp; Treatment Options</h4>
          <ul class="result-list">${listHtml(r.treatments)}</ul>
          ${medsHtml}
          ${(r.recommended_medicines || []).length ? `<div style="margin-top:12px;"><button class="btn btn-primary btn-sm" type="button" id="findShopsFromReportBtn">Find Nearby Medicine Shops on Map &rarr;</button></div>` : ""}
          ${r.medicines_note ? `<p style="margin-top:10px; font-size:0.8rem; color:#fde68a;"><strong>Safety Note:</strong> ${escapeHtml(r.medicines_note)}</p>` : ""}
        </div>

        <div class="result-box full">
          <h4>G. Step-by-Step Farmer Action Plan</h4>
          <ul class="result-list">${listHtml(r.action_plan)}</ul>
        </div>

        ${onlineSectionHtml}
        ${topPredsHtml ? `<div class="result-box full"><h4>Top Model Probabilities</h4>${topPredsHtml}</div>` : ""}
        ${renderQualitySection(r.image_quality)}
      </div>
    `;
  }

  function attachReportActions(report) {
    const btn = $("printReportBtn");
    if (btn) btn.addEventListener("click", () => printDiagnosisReport(report));
    const rescan = $("rescanBtn");
    if (rescan) {
      rescan.addEventListener("click", () => {
        clearSelectedFile();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }
    const shopBtn = $("findShopsFromReportBtn");
    if (shopBtn) {
      shopBtn.addEventListener("click", () => {
        const kw = report.find_shops_keyword || "";
        navigateTo("map");
        setTimeout(() => {
          const inp = $("shopMedicineInput");
          if (inp && kw) inp.value = kw;
          triggerFindNearbyShops();
        }, 300);
      });
    }
  }

  function triggerFindNearbyShops() {
    const statusEl = $("nearbyShopsStatus");
    const grid = $("nearbyShopsGrid");
    const medInput = $("shopMedicineInput");
    const medicine = medInput ? medInput.value.trim() : "";

    if (!navigator.geolocation) {
      statusEl.innerHTML = `<span style="color:#fca5a5;">Geolocation is not supported by your browser.</span>`;
      return;
    }

    statusEl.innerHTML = `<span style="color:var(--neon);">Requesting your location &amp; searching real nearby agricultural medicine shops...</span>`;
    grid.innerHTML = "";

    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude, longitude } = pos.coords;
        try {
          const data = await NanoAPI.nearbyShops(latitude, longitude, medicine);
          const shops = data.shops || [];
          NanoMap.plotNearbyShops(shops, latitude, longitude);

          const gmapsLink = `<a href="${escapeHtml(data.google_maps_search_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm" style="margin-left:8px;">Open All in Google Maps &nearr;</a>`;

          if (!shops.length) {
            statusEl.innerHTML = `
              <div class="alert-banner alert-amber" style="margin:0; justify-content:space-between; flex-wrap:wrap;">
                <div>No agricultural shops were tagged within ${escapeHtml(data.radius_km)} km on OpenStreetMap. Use Google Maps to view all registered local pesticide/fertilizer dealers near you!</div>
                ${gmapsLink}
              </div>`;
            return;
          }

          statusEl.innerHTML = `
            <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;">
              <span>Found <strong>${shops.length}</strong> real shop(s) within ${escapeHtml(data.radius_km)} km via OpenStreetMap. <small style="color:var(--text-muted);">${escapeHtml(data.disclaimer)}</small></span>
              ${gmapsLink}
            </div>`;

          grid.innerHTML = shops
            .map(
              (s, idx) => `
              <div class="med-card glass" style="padding:14px; gap:6px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
                  <strong style="font-size:0.9rem; color:#fff;">${escapeHtml(s.name)}</strong>
                  <span class="badge badge-amber">${escapeHtml(s.distance_km)} km</span>
                </div>
                <div style="font-size:0.75rem; color:var(--neon);">${escapeHtml(s.category)}</div>
                <div style="font-size:0.76rem; color:var(--text-secondary);">${escapeHtml(s.address)}</div>
                ${s.phone ? `<div style="font-size:0.75rem; color:#bbf7d0;">Phone: ${escapeHtml(s.phone)}</div>` : ""}
                ${s.opening_hours ? `<div style="font-size:0.72rem; color:var(--text-muted);">Hours: ${escapeHtml(s.opening_hours)}</div>` : ""}
                <div style="display:flex; gap:6px; margin-top:6px;">
                  <button class="btn btn-secondary btn-sm" type="button" data-focus-shop="${idx}">Show Pin</button>
                  <a class="btn btn-primary btn-sm" href="${escapeHtml(s.directions_url)}" target="_blank" rel="noopener noreferrer">Directions &nearr;</a>
                </div>
              </div>`
            )
            .join("");

          grid.querySelectorAll("[data-focus-shop]").forEach((b) => {
            b.addEventListener("click", () => {
              const s = shops[Number(b.dataset.focusShop)];
              if (s) {
                NanoMap.focusShop(s.lat, s.lng, Number(b.dataset.focusShop));
                $("diseaseMap")?.scrollIntoView({ behavior: "smooth", block: "center" });
              }
            });
          });
        } catch (err) {
          statusEl.innerHTML = `<span style="color:#fca5a5;">Could not search shops: ${escapeHtml(err.message)}</span>`;
        }
      },
      () => {
        statusEl.innerHTML = `<div class="alert-banner alert-amber" style="margin:0;">Location permission denied. Allow location access in your browser to show nearby agricultural medicine shops.</div>`;
      },
      { enableHighAccuracy: true, timeout: 12000 }
    );
  }

  function printDiagnosisReport(r) {
    const container = $("printReport");
    const imgUrl = NanoAPI.resolveImageUrl(r.image_url);
    const li = (arr) => (arr || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("");
    container.innerHTML = `
      <div class="print-header">
        <div>
          <h1 style="font-size:20px; color:#14532d; margin:0;">Nano AI Plant Assistant — Screening Report</h1>
          <div style="font-size:12px; color:#555;">SNS College of Technology · AI-Powered Plant Health Detection</div>
        </div>
        <div style="text-align:right; font-size:11px; color:#555;">
          Generated: ${escapeHtml(formatDate(r.created_at || new Date().toISOString()))}<br/>
          Mode: ${r.model_loaded ? "Trained AI Inference" : "Image Quality Diagnostics Only"}
        </div>
      </div>
      <div class="print-grid">
        ${imgUrl ? `<img src="${escapeHtml(imgUrl)}" alt="Leaf photo" />` : `<div style="border:1px solid #ccc; height:150px; display:grid; place-items:center;">No Image</div>`}
        <div>
          <p><strong>Plant Identification:</strong> ${escapeHtml(r.plant_name || "Awaiting AI Model")}</p>
          <p><strong>Predicted Disease / Status:</strong> ${escapeHtml(r.disease_name || r.classification || "Model Not Loaded")}</p>
          <p><strong>Confidence:</strong> ${r.confidence != null ? `${escapeHtml(r.confidence)}%` : "N/A (No model loaded)"}</p>
          <p style="margin-top:8px; font-size:11px; color:#444;"><em>${escapeHtml(r.disclaimer || "")}</em></p>
        </div>
      </div>
      ${r.affected_parts ? `<div class="print-section"><h3>What Is Affected &amp; Impact</h3><p style="font-size:12px;">${escapeHtml(r.affected_parts)} ${escapeHtml(r.impact || "")}</p></div>` : ""}
      ${r.symptoms ? `<div class="print-section"><h3>Visible Symptoms</h3><ul>${li(r.symptoms)}</ul></div>` : ""}
      ${r.prevention ? `<div class="print-section"><h3>Prevention Methods</h3><ul>${li(r.prevention)}</ul></div>` : ""}
      ${r.treatments ? `<div class="print-section"><h3>Treatment Guidance</h3><ul>${li(r.treatments)}</ul></div>` : ""}
      ${r.action_plan ? `<div class="print-section"><h3>Farmer Action Plan</h3><ul>${li(r.action_plan)}</ul></div>` : ""}
      <div class="print-footer">
        Disclaimer: This report is generated by an educational AI-assisted screening tool and does not replace confirmation by a certified agronomist or Krishi Vigyan Kendra (KVK).
      </div>
    `;
    window.print();
  }

  // ---------- Plant Library ----------
  async function loadPlantLibrary() {
    const grid = $("plantLibraryGrid");
    const search = $("plantSearchInput").value.trim();
    grid.innerHTML = `<p style="color:var(--text-secondary);">Loading plant knowledge library...</p>`;
    try {
      const data = await NanoAPI.plants(search, state.plantCategory);
      state.plantsCache = data.items || [];
      if (!state.plantsCache.length) {
        grid.innerHTML = `<div class="glass" style="padding:24px; border-radius:16px; grid-column:1/-1; text-align:center;">No matching plants found.</div>`;
        return;
      }
      grid.innerHTML = state.plantsCache
        .map(
          (p) => `
        <article class="plant-card glass">
          <div class="plant-card-top">
            <div class="plant-thumb">${escapeHtml(p.icon_symbol || "🌿")}</div>
            <div>
              <span class="badge badge-green" style="margin-bottom:4px;">${escapeHtml(p.category)}</span>
              <h4>${escapeHtml(p.common_name)}</h4>
              <div class="plant-sci">${escapeHtml(p.scientific_name)}</div>
            </div>
          </div>
          <p style="font-size:0.84rem; color:var(--text-secondary); flex:1;">${escapeHtml(p.description)}</p>
          <div style="font-size:0.78rem; color:var(--text-muted);"><strong>Common Risks:</strong> ${escapeHtml((p.common_diseases || []).slice(0, 2).join(", "))}</div>
          <button class="btn btn-secondary btn-sm" type="button" data-plant-id="${escapeHtml(p.id)}">View Full Care Guide &rarr;</button>
        </article>`
        )
        .join("");

      grid.querySelectorAll("[data-plant-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const found = state.plantsCache.find((x) => x.id === btn.dataset.plantId);
          if (found) openPlantModal(found);
        });
      });
    } catch {
      grid.innerHTML = `<div class="alert-banner alert-red" style="grid-column:1/-1;">Unable to load plant library. Make sure the backend API is running.</div>`;
    }
  }

  function openPlantModal(p) {
    NanoAPI.logActivity("Viewed plant", p.common_name);
    $("detailModalBody").innerHTML = `
      <div style="display:flex; align-items:center; gap:14px; margin-bottom:16px;">
        <div class="plant-thumb" style="width:72px; height:72px; font-size:2.2rem;">${escapeHtml(p.icon_symbol || "🌿")}</div>
        <div>
          <span class="badge badge-green">${escapeHtml(p.category)}</span>
          <h2 style="margin-top:4px;">${escapeHtml(p.common_name)}</h2>
          <div class="plant-sci">${escapeHtml(p.scientific_name)}</div>
        </div>
      </div>
      <p style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:16px;">${escapeHtml(p.description)}</p>
      <div class="result-grid">
        <div class="result-box"><h4>Growing Conditions</h4><p style="font-size:0.85rem; color:var(--text-secondary);">${escapeHtml(p.growing_conditions)}</p></div>
        <div class="result-box"><h4>Water Requirements</h4><p style="font-size:0.85rem; color:var(--text-secondary);">${escapeHtml(p.water_requirements)}</p></div>
        <div class="result-box full"><h4>Soil Requirements</h4><p style="font-size:0.85rem; color:var(--text-secondary);">${escapeHtml(p.soil_requirements)}</p></div>
        <div class="result-box"><h4>Common Diseases</h4><ul class="result-list">${(p.common_diseases || []).map((d) => `<li>${escapeHtml(d)}</li>`).join("")}</ul></div>
        <div class="result-box"><h4>Prevention</h4><p style="font-size:0.85rem; color:var(--text-secondary);">${escapeHtml(p.prevention_info)}</p></div>
      </div>
    `;
    $("detailModal").classList.add("open");
  }

  // ---------- Plant History ----------
  async function loadHistory() {
    const grid = $("historyGrid");
    const search = $("historySearchInput").value.trim();
    grid.innerHTML = `<p style="color:var(--text-secondary);">Loading scan history from SQLite...</p>`;
    try {
      const data = await NanoAPI.history(search, state.historyFilter);
      const items = data.items || [];
      if (!items.length) {
        grid.innerHTML = `<div class="glass" style="padding:36px; border-radius:18px; grid-column:1/-1; text-align:center;">
          <h4>No Scan Records Found</h4>
          <p style="font-size:0.86rem; color:var(--text-secondary); margin:8px 0 16px;">Upload a leaf photograph in the Scanner to save persistent records here.</p>
          <button class="btn btn-primary btn-sm" type="button" data-goto="scan">Start Scanning</button>
        </div>`;
        grid.querySelector("[data-goto='scan']")?.addEventListener("click", () => navigateTo("scan"));
        return;
      }

      grid.innerHTML = items
        .map((item) => {
          const badgeCls =
            item.classification === "Healthy"
              ? "badge-green"
              : item.classification === "Diseased"
              ? "badge-red"
              : "badge-amber";
          const imgUrl = NanoAPI.resolveImageUrl(item.image_url);
          return `
            <article class="history-card glass">
              <img class="history-thumb" src="${escapeHtml(imgUrl)}" alt="${escapeHtml(item.plant_name)}" />
              <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
                <span class="badge ${badgeCls}">${escapeHtml(item.classification)}</span>
                <span style="font-size:0.74rem; color:var(--text-muted);">${escapeHtml(formatDate(item.created_at))}</span>
              </div>
              <div>
                <h4>${escapeHtml(item.plant_name)}</h4>
                <p style="font-size:0.84rem; color:var(--text-secondary);">${escapeHtml(item.disease_name)}</p>
                ${item.confidence != null ? `<small style="color:var(--neon);">Confidence: ${escapeHtml(item.confidence)}%</small>` : `<small style="color:#fde68a;">Image quality checked (no model)</small>`}
              </div>
              <div style="display:flex; gap:8px; margin-top:auto;">
                <button class="btn btn-secondary btn-sm" style="flex:1;" type="button" data-view-scan="${item.id}">Open Report</button>
                <button class="btn btn-danger btn-sm" type="button" data-del-scan="${item.id}">Delete</button>
              </div>
            </article>`;
        })
        .join("");

      grid.querySelectorAll("[data-view-scan]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            const full = await NanoAPI.historyItem(btn.dataset.viewScan);
            const merged = {
              ...full.report,
              image_url: full.image_url,
              created_at: full.created_at,
              plant_name: full.plant_name,
              disease_name: full.disease_name,
              confidence: full.confidence,
              model_loaded: full.model_loaded,
            };
            $("detailModalBody").innerHTML = renderReportHtml(merged);
            $("detailModal").classList.add("open");
            $("detailModalBody").querySelector("#printReportBtn")?.addEventListener("click", () => printDiagnosisReport(merged));
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });

      grid.querySelectorAll("[data-del-scan]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await NanoAPI.deleteHistory(btn.dataset.delScan);
            showToast("Scan record deleted from SQLite.");
            loadHistory();
            loadDashboardStats();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
    } catch {
      grid.innerHTML = `<div class="alert-banner alert-red" style="grid-column:1/-1;">Unable to load history. Ensure the backend API is running.</div>`;
    }
  }

  // ---------- Basic Medicines ----------
  async function loadMedicines() {
    const grid = $("medicinesGrid");
    const search = $("medSearchInput").value.trim();
    grid.innerHTML = `<p style="color:var(--text-secondary);">Loading treatment references...</p>`;
    try {
      const data = await NanoAPI.medicines(search, state.medCategory);
      const items = data.items || [];
      if (!items.length) {
        grid.innerHTML = `<div class="glass" style="padding:24px; border-radius:16px; grid-column:1/-1; text-align:center;">No matching treatments found.</div>`;
        return;
      }
      grid.innerHTML = items
        .map((m) => {
          const catBadge =
            m.category === "Biological"
              ? "badge-green"
              : m.category === "Organic"
              ? "badge-teal"
              : m.category === "Cultural"
              ? "badge-neutral"
              : "badge-amber";
          return `
            <article class="med-card glass">
              <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px;">
                <div>
                  <span class="badge ${catBadge}" style="margin-bottom:6px;">${escapeHtml(m.category)}</span>
                  <h4>${escapeHtml(m.name)}</h4>
                </div>
              </div>
              <p style="font-size:0.83rem; color:var(--text-secondary);"><strong>Active Ingredient:</strong> ${escapeHtml(m.active_ingredient)}</p>
              <p style="font-size:0.83rem; color:var(--text-secondary);"><strong>Target Crops:</strong> ${escapeHtml(m.target_crops)}</p>
              <p style="font-size:0.83rem; color:var(--text-secondary);"><strong>Intended Control:</strong> ${escapeHtml(m.target_diseases)}</p>
              <div style="padding:10px 12px; border-radius:10px; background:rgba(245,158,11,0.08); border:1px solid rgba(245,158,11,0.28); font-size:0.78rem; color:#fef3c7;">
                <strong>Precautions:</strong> ${escapeHtml(m.precautions)}
              </div>
              <p style="font-size:0.78rem; color:var(--text-muted);"><strong>Safety:</strong> ${escapeHtml(m.safety_info)}</p>
              <p style="font-size:0.74rem; color:#86efac;"><strong>Reference:</strong> ${escapeHtml(m.reference)}</p>
            </article>`;
        })
        .join("");
    } catch {
      grid.innerHTML = `<div class="alert-banner alert-red" style="grid-column:1/-1;">Unable to load treatments. Ensure the backend API is running.</div>`;
    }
  }

  // ---------- Disease Map ----------
  async function loadDiseaseMap() {
    const list = $("regionList");
    try {
      const data = await NanoAPI.diseaseMap();
      state.regionsCache = data.regions || [];

      list.innerHTML = state.regionsCache
        .map(
          (r) => `
          <button class="region-item" type="button" data-region-id="${escapeHtml(r.id)}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:4px;">
              <strong style="font-size:0.9rem; color:#fff;">${escapeHtml(r.region)}</strong>
              <span class="badge ${r.risk_level === "Elevated" ? "badge-amber" : "badge-green"}">${escapeHtml(r.risk_level)}</span>
            </div>
            <div style="font-size:0.74rem; color:var(--neon); margin-bottom:4px;">${escapeHtml(r.zone)}</div>
            <div style="font-size:0.78rem; color:var(--text-secondary);">Crops: ${escapeHtml(r.major_crops.join(", "))}</div>
          </button>`
        )
        .join("");

      const highlightRegion = (id) => {
        list.querySelectorAll(".region-item").forEach((el) => el.classList.toggle("active", el.dataset.regionId === id));
      };

      list.querySelectorAll(".region-item").forEach((btn) => {
        btn.addEventListener("click", () => {
          const found = state.regionsCache.find((x) => x.id === btn.dataset.regionId);
          highlightRegion(btn.dataset.regionId);
          NanoMap.focusRegion(found);
        });
      });

      NanoMap.initMap(state.regionsCache, highlightRegion);
    } catch {
      list.innerHTML = `<div class="alert-banner alert-red">Unable to load geographical reference data.</div>`;
    }
  }

  // ---------- Nano Sensors ----------
  async function loadSensors() {
    try {
      const data = await NanoAPI.sensors();
      state.sensorsCache = data;

      const modeBadge = $("sensorModeBadge");
      const banner = $("sensorNoticeBanner");
      if (data.is_demo_data) {
        modeBadge.className = "badge badge-amber";
        modeBadge.textContent = "Demonstration Data — No Hardware Connected";
        banner.style.display = "flex";
      } else {
        modeBadge.className = "badge badge-green";
        modeBadge.textContent = "Live Sensor Feed Connected";
        banner.style.display = "none";
      }

      if (data.latest) {
        $("kpiMoisture").textContent = `${Number(data.latest.soil_moisture).toFixed(1)}%`;
        $("kpiTemp").textContent = `${Number(data.latest.temperature).toFixed(1)} °C`;
        $("kpiHumidity").textContent = `${Number(data.latest.humidity).toFixed(1)}%`;
        $("kpiPh").textContent = `${Number(data.latest.soil_ph).toFixed(1)}`;
      }

      if (data.stress_assessment) {
        const s = data.stress_assessment;
        $("stressScoreVal").textContent = `${s.stress_score}/100`;
        $("stressSummaryText").textContent = s.summary;
        const sb = $("stressLevelBadge");
        sb.textContent = s.stress_level;
        sb.className = `badge ${s.stress_level === "Optimal" ? "badge-green" : s.stress_level === "Moderate Stress" ? "badge-amber" : "badge-red"}`;
        $("stressFactorsList").innerHTML = s.factors.map((f) => `<li>${escapeHtml(f)}</li>`).join("");
      }

      renderSensorCharts(data.history || []);
    } catch {
      showToast("Unable to load sensor telemetry from backend.", "error");
    }
  }

  function renderSensorCharts(history) {
    const labels = history.map((h) => h.recorded_at);
    NanoCharts.drawDualLineChart(
      "moistureChart",
      labels,
      { label: "Soil Moisture (%)", values: history.map((h) => h.soil_moisture), min: 20, max: 95, color: "#4ade80", fill: "rgba(74, 222, 128, 0.22)" },
      { label: "Humidity (%)", values: history.map((h) => h.humidity), min: 20, max: 95, color: "#2dd4bf" }
    );
    NanoCharts.drawDualLineChart(
      "tempPhChart",
      labels,
      { label: "Temp (°C)", values: history.map((h) => h.temperature), min: 10, max: 45, color: "#f59e0b", fill: "rgba(245, 158, 11, 0.16)" },
      { label: "Soil pH", values: history.map((h) => h.soil_ph), min: 4, max: 9, color: "#a3e635", decimals: 1 }
    );
  }

  // ---------- Full-Screen Login Gate & Auth (Login / Register / Logout) ----------
  let gateMode = "login";

  function showAuthGate() {
    document.body.classList.add("auth-locked");
    $("authGate")?.classList.remove("hidden");
  }

  function hideAuthGate() {
    document.body.classList.remove("auth-locked");
    $("authGate")?.classList.add("hidden");
  }

  function setGateMode(mode) {
    gateMode = mode;
    const isReg = mode === "register";
    const isReset = mode === "reset";
    $("gateTabLogin")?.classList.toggle("active", mode === "login");
    $("gateTabRegister")?.classList.toggle("active", isReg);
    if ($("gateNameGroup")) $("gateNameGroup").style.display = isReg ? "block" : "none";
    if ($("gatePassLabel")) {
      $("gatePassLabel").textContent = isReset
        ? "New Website Password (any 5+ letters/numbers)"
        : "Website Password (NOT your email password)";
    }
    if ($("gateSubmitBtn")) {
      $("gateSubmitBtn").textContent = isReset
        ? "Set New Password & Open App →"
        : isReg
        ? "Create Account & Open App →"
        : "Sign In & Open App →";
    }
    if ($("gateForgotBtn")) {
      $("gateForgotBtn").style.display = isReset ? "none" : "inline";
    }
    if ($("gateErrorMsg")) $("gateErrorMsg").style.display = "none";
  }

  function updateAuthButton() {
    $("authBtnLabel").textContent = state.user ? `Logout (${state.user.name.split(" ")[0]})` : "Login";
  }

  async function restoreSession() {
    if (!NanoAPI.getToken()) {
      showAuthGate();
      return;
    }
    try {
      const res = await NanoAPI.me();
      state.user = res.user;
      hideAuthGate();
    } catch {
      NanoAPI.setToken("");
      state.user = null;
      showAuthGate();
    }
    updateAuthButton();
  }

  function setAuthMode(mode) {
    state.authMode = mode;
    const isReg = mode === "register";
    $("authModalTitle").textContent = isReg ? "Create Account" : "Sign In to Nano AI";
    $("authNameGroup").style.display = isReg ? "block" : "none";
    $("authSubmitBtn").textContent = isReg ? "Create Account" : "Sign In";
    $("authSwitchText").textContent = isReg ? "Already have an account?" : "New here?";
    $("authSwitchBtn").textContent = isReg ? "Sign in" : "Create account";
    $("authErrorMsg").style.display = "none";
  }

  // ---------- Bind Events ----------
  function bindEvents() {
    // Nav links & data-goto buttons
    document.querySelectorAll("[data-nav]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        navigateTo(el.dataset.nav);
      });
    });

    document.querySelectorAll("[data-goto]").forEach((el) => {
      el.addEventListener("click", () => navigateTo(el.dataset.goto));
    });

    $("mobileToggle").addEventListener("click", () => $("navLinks").classList.toggle("open"));

    // Hero Learn More Tulsi
    $("learnTulsiBtn").addEventListener("click", async () => {
      navigateTo("library");
      setTimeout(async () => {
        try {
          const data = await NanoAPI.plants("Tulsi", "All");
          if (data.items && data.items[0]) openPlantModal(data.items[0]);
        } catch {
          // Library already displays error if offline
        }
      }, 220);
    });

    // Hero Leaf Scanner widget
    $("heroFileInput").addEventListener("change", (e) => {
      const file = e.target.files?.[0];
      if (validateAndSetFile(file, true)) {
        showToast("Leaf loaded! Click Scan Now to analyse.");
      }
    });

    $("heroScanNowBtn").addEventListener("click", () => {
      navigateTo("scan");
      if (state.selectedFile) {
        setTimeout(() => runAiAnalysis(), 220);
      }
    });

    // Main Scanner Dropzone & Buttons
    const dz = $("scanDropzone");
    const fileInput = $("scanFileInput");
    dz.addEventListener("click", () => fileInput.click());
    $("uploadTriggerBtn").addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => validateAndSetFile(e.target.files?.[0]));
    $("scanCameraFallbackInput").addEventListener("change", (e) => validateAndSetFile(e.target.files?.[0]));

    ["dragenter", "dragover"].forEach((ev) =>
      dz.addEventListener(ev, (e) => {
        e.preventDefault();
        dz.classList.add("dragover");
      })
    );
    ["dragleave", "drop"].forEach((ev) =>
      dz.addEventListener(ev, (e) => {
        e.preventDefault();
        dz.classList.remove("dragover");
      })
    );
    dz.addEventListener("drop", (e) => {
      const file = e.dataTransfer?.files?.[0];
      validateAndSetFile(file);
    });

    $("cameraTriggerBtn").addEventListener("click", openCamera);
    $("closeCameraModal").addEventListener("click", closeCamera);
    $("cancelCameraBtn").addEventListener("click", closeCamera);
    $("capturePhotoBtn").addEventListener("click", captureFromCamera);
    $("removeImageBtn").addEventListener("click", clearSelectedFile);
    $("analyseBtn").addEventListener("click", runAiAnalysis);

    // Library filters
    let plantTimer;
    $("plantSearchInput").addEventListener("input", () => {
      clearTimeout(plantTimer);
      plantTimer = setTimeout(loadPlantLibrary, 220);
    });
    $("plantCategoryChips").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      $("plantCategoryChips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.plantCategory = chip.dataset.cat;
      loadPlantLibrary();
    });

    // History filters
    let histTimer;
    $("historySearchInput").addEventListener("input", () => {
      clearTimeout(histTimer);
      histTimer = setTimeout(loadHistory, 220);
    });
    $("historyFilterChips").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      $("historyFilterChips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.historyFilter = chip.dataset.status;
      loadHistory();
    });

    // Medicines filters
    let medTimer;
    $("medSearchInput").addEventListener("input", () => {
      clearTimeout(medTimer);
      medTimer = setTimeout(loadMedicines, 220);
    });
    $("medCategoryChips").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      $("medCategoryChips").querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.medCategory = chip.dataset.cat;
      loadMedicines();
    });

    // Map nearby medicine shop finder
    $("findNearbyShopsBtn")?.addEventListener("click", triggerFindNearbyShops);

    // Map voluntary geolocation
    $("locateUserBtn").addEventListener("click", () => {
      const strip = $("userWeatherStrip");
      strip.style.display = "block";
      NanoMap.locateAndCheckWeather((status, payload) => {
        if (status === "loading") {
          strip.innerHTML = `<div class="alert-banner alert-teal" style="margin:0;">${escapeHtml(payload)}</div>`;
        } else if (status === "error") {
          strip.innerHTML = `<div class="alert-banner alert-amber" style="margin:0;">${escapeHtml(payload)}</div>`;
        } else if (status === "location_only") {
          strip.innerHTML = `<div class="alert-banner alert-green" style="margin:0;">Centered near ${escapeHtml(payload.lat)}, ${escapeHtml(payload.lng)}. Live weather API is offline right now.</div>`;
        } else {
          strip.innerHTML = `
            <div class="alert-banner alert-green" style="margin:0; justify-content:space-between; flex-wrap:wrap;">
              <div>
                <strong>Local Weather-Based Disease Risk (${escapeHtml(payload.lat)}, ${escapeHtml(payload.lng)})</strong> &middot;
                Temp: <strong>${escapeHtml(payload.temp)}&deg;C</strong> &middot;
                Humidity: <strong>${escapeHtml(payload.hum)}%</strong> &middot;
                Precip: <strong>${escapeHtml(payload.rain)} mm</strong>
                <div style="font-size:0.82rem; margin-top:4px;">${escapeHtml(payload.riskNote)}</div>
              </div>
              <span class="badge ${payload.badgeClass}">Open-Meteo Live</span>
            </div>`;
        }
      });
    });

    // Sensor demo simulator
    $("sensorSimForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await NanoAPI.addSensor({
          node_id: "DEMO-SIM-01",
          soil_moisture: parseFloat($("inMoisture").value),
          temperature: parseFloat($("inTemp").value),
          humidity: parseFloat($("inHumidity").value),
          soil_ph: parseFloat($("inPh").value),
          is_demo: true,
        });
        showToast("Demo sensor reading logged & stress score updated!");
        loadSensors();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // Detail modal close
    $("closeDetailModal").addEventListener("click", () => $("detailModal").classList.remove("open"));
    $("detailModal").addEventListener("click", (e) => {
      if (e.target === $("detailModal")) $("detailModal").classList.remove("open");
    });

    // Full-screen Login Gate tabs & form
    $("gateTabLogin")?.addEventListener("click", () => setGateMode("login"));
    $("gateTabRegister")?.addEventListener("click", () => setGateMode("register"));
    $("gateForgotBtn")?.addEventListener("click", () => setGateMode("reset"));
    $("gateAuthForm")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const errBox = $("gateErrorMsg");
      const btn = $("gateSubmitBtn");
      errBox.style.display = "none";
      const email = $("gateEmail").value.trim();
      const pass = $("gatePassword").value;
      const name = $("gateName").value.trim();
      if (pass.length < 5) {
        errBox.textContent = "Website password must be at least 5 letters or characters.";
        errBox.style.display = "block";
        return;
      }
      btn.disabled = true;
      try {
        const res = gateMode === "reset"
          ? await NanoAPI.resetPassword(email, pass)
          : gateMode === "register"
          ? await NanoAPI.register(name, email, pass)
          : await NanoAPI.login(email, pass);
        NanoAPI.setToken(res.token);
        state.user = res.user;
        updateAuthButton();
        hideAuthGate();
        showToast(gateMode === "reset" ? `New password saved! Welcome, ${res.user.name}!` : `Welcome, ${res.user.name}!`);
      } catch (err) {
        if (gateMode === "login" && /invalid email or password/i.test(err.message)) {
          errBox.innerHTML = `Wrong website password or new email. Tap <strong>Create Account</strong> or <strong>Forgot password?</strong> below to set a new website-only password (5+ chars).`;
        } else {
          errBox.textContent = err.message;
        }
        errBox.style.display = "block";
      } finally {
        btn.disabled = false;
      }
    });

    // Auth modal & actions
    $("authBtn").addEventListener("click", async () => {
      if (state.user) {
        try { await NanoAPI.logout(); } catch {}
        NanoAPI.setToken("");
        state.user = null;
        updateAuthButton();
        setGateMode("login");
        showAuthGate();
        showToast("Signed out successfully.");
      } else {
        setGateMode("login");
        showAuthGate();
      }
    });
    $("closeAuthModal").addEventListener("click", () => $("authModal").classList.remove("open"));
    $("authModal").addEventListener("click", (e) => {
      if (e.target === $("authModal")) $("authModal").classList.remove("open");
    });
    $("authSwitchBtn").addEventListener("click", () => setAuthMode(state.authMode === "login" ? "register" : "login"));

    $("authForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errBox = $("authErrorMsg");
      errBox.style.display = "none";
      const email = $("authEmail").value.trim();
      const pass = $("authPassword").value;
      const name = $("authName").value.trim();
      try {
        const res = state.authMode === "register"
          ? await NanoAPI.register(name, email, pass)
          : await NanoAPI.login(email, pass);
        NanoAPI.setToken(res.token);
        state.user = res.user;
        updateAuthButton();
        $("authModal").classList.remove("open");
        showToast(`Welcome, ${res.user.name}!`);
      } catch (err) {
        errBox.textContent = err.message;
        errBox.style.display = "block";
      }
    });

    // Redraw sensor charts on resize
    window.addEventListener("resize", () => {
      if (state.currentPage === "sensors" && state.sensorsCache) {
        renderSensorCharts(state.sensorsCache.history || []);
      }
    });

    // Populate dynamic live sensor API endpoint snippet for production & local
    const epBlock = $("sensorEndpointBlock");
    if (epBlock && window.location.protocol.startsWith("http")) {
      epBlock.textContent =
`POST ${window.location.origin}/api/sensors
{
  "node_id": "ESP32-FIELD-01",
  "soil_moisture": 54.5, "temperature": 27.2,
  "humidity": 66.0, "soil_ph": 6.5, "is_demo": false
}`;
    }

    // Hash change routing
    window.addEventListener("hashchange", () => {
      const hashPage = window.location.hash.replace("#", "") || "home";
      if (hashPage !== state.currentPage) navigateTo(hashPage);
    });
  }

  // ---------- Initialize ----------
  async function init() {
    bindEvents();
    await checkBackendHealth();
    await restoreSession();
    const initialHash = window.location.hash.replace("#", "") || "home";
    navigateTo(initialHash);
    if (initialHash === "home") loadDashboardStats();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
