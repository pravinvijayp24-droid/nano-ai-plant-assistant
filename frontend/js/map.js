/**
 * Nano AI Plant Assistant — Leaflet Geographical Disease Reference Map
 * Displays static educational crop-disease risk profiles + voluntary geolocation weather check.
 */
(function (global) {
  let mapInstance = null;
  let markers = {};
  let userMarker = null;

  function renderOfflineFallback(container, regions) {
    container.innerHTML = `
      <div style="padding:24px; height:100%; overflow-y:auto; display:flex; flex-direction:column; justify-content:center; gap:12px;">
        <div class="badge badge-amber" style="width:fit-content;">Interactive Map Tiles Offline</div>
        <h4 style="color:#fff;">Regional Crop-Disease Reference Profiles</h4>
        <p style="font-size:0.84rem; color:var(--text-secondary);">
          Leaflet tiles require an internet connection to render map imagery. All regional reference data remains accessible in the list on the right (${regions.length} agricultural zones loaded).
        </p>
      </div>
    `;
  }

  function initMap(regions, onSelectRegion) {
    const mapEl = document.getElementById("diseaseMap");
    if (!mapEl) return;

    if (typeof L === "undefined") {
      renderOfflineFallback(mapEl, regions);
      return;
    }

    if (!mapInstance) {
      mapInstance = L.map("diseaseMap", {
        center: [16.5, 78.2],
        zoom: 5,
        scrollWheelZoom: true,
      });

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18,
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(mapInstance);
    }

    // Clear old markers
    Object.values(markers).forEach((m) => mapInstance.removeLayer(m));
    markers = {};

    regions.forEach((r) => {
      const color = r.risk_level === "Elevated" ? "#f59e0b" : "#4ade80";
      const marker = L.circleMarker([r.lat, r.lng], {
        radius: 10,
        fillColor: color,
        color: "#052211",
        weight: 2,
        opacity: 1,
        fillOpacity: 0.9,
      }).addTo(mapInstance);

      marker.bindPopup(`
        <div style="min-width:210px;">
          <strong style="font-size:14px; color:#bbf7d0;">${r.region}</strong><br/>
          <span style="font-size:11px; color:#94a3b8;">${r.zone}</span>
          <p style="margin:6px 0 4px; font-size:12px;"><strong>Major Crops:</strong> ${r.major_crops.join(", ")}</p>
          <p style="margin:0; font-size:11.5px; color:#fef08a;"><strong>Seasonal Risk:</strong> ${r.common_seasonal_risks[0]}</p>
          <p style="margin:6px 0 0; font-size:10px; color:#94a3b8;">Static reference profile (not live outbreak)</p>
        </div>
      `);

      marker.on("click", () => {
        if (typeof onSelectRegion === "function") onSelectRegion(r.id);
      });

      markers[r.id] = marker;
    });

    setTimeout(() => mapInstance && mapInstance.invalidateSize(), 200);
  }

  function focusRegion(region) {
    if (!mapInstance || !region) return;
    mapInstance.setView([region.lat, region.lng], 8, { animate: true });
    if (markers[region.id]) markers[region.id].openPopup();
  }

  async function locateAndCheckWeather(onStatus) {
    if (!navigator.geolocation) {
      onStatus("error", "Geolocation is not supported by your browser.");
      return;
    }

    onStatus("loading", "Requesting your voluntary browser location...");

    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude, longitude } = pos.coords;
        if (mapInstance && typeof L !== "undefined") {
          if (userMarker) mapInstance.removeLayer(userMarker);
          userMarker = L.circleMarker([latitude, longitude], {
            radius: 9,
            fillColor: "#2dd4bf",
            color: "#ffffff",
            weight: 2,
            fillOpacity: 0.95,
          })
            .addTo(mapInstance)
            .bindPopup("<strong>Your Approximate Location</strong>")
            .openPopup();
          mapInstance.setView([latitude, longitude], 8, { animate: true });
        }

        try {
          const url = `https://api.open-meteo.com/v1/forecast?latitude=${latitude.toFixed(4)}&longitude=${longitude.toFixed(4)}&current=temperature_2m,relative_humidity_2m,precipitation&timezone=auto`;
          const res = await fetch(url);
          if (!res.ok) throw new Error("Weather API unavailable");
          const data = await res.json();
          const cur = data.current || {};
          const temp = cur.temperature_2m;
          const hum = cur.relative_humidity_2m;
          const rain = cur.precipitation;

          let riskNote = "Moderate ambient weather — maintain routine weekly leaf scouting.";
          let badgeClass = "badge-green";
          if (hum >= 82 && temp >= 12 && temp <= 26) {
            riskNote = "Elevated humidity/cool conditions favor fungal blights (e.g., Late Blight, Leaf Mold). Inspect foliage closely.";
            badgeClass = "badge-amber";
          } else if (temp >= 34 && hum <= 40) {
            riskNote = "Hot, dry conditions increase evapotranspiration & spider mite risk. Monitor root-zone moisture.";
            badgeClass = "badge-amber";
          }

          onStatus("ok", {
            lat: latitude.toFixed(3),
            lng: longitude.toFixed(3),
            temp,
            hum,
            rain,
            riskNote,
            badgeClass,
          });
        } catch {
          onStatus("location_only", {
            lat: latitude.toFixed(3),
            lng: longitude.toFixed(3),
          });
        }
      },
      () => {
        onStatus("error", "Location permission denied or unavailable. You can still browse all regional profiles.");
      },
      { enableHighAccuracy: false, timeout: 10000 }
    );
  }

  global.NanoMap = { initMap, focusRegion, locateAndCheckWeather };
})(window);
