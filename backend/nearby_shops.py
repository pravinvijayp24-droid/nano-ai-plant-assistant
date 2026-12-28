"""
Nano AI Plant Assistant — Real Nearby Agricultural & Medicine Shop Finder
Queries the live public OpenStreetMap Overpass API (zero API key required, zero fake shops!).
Always includes real Google Maps search & turn-by-turn directions links as backup for rural areas
where OpenStreetMap shop tags may be sparse.
"""

from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from typing import Any, Dict, List

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

CATEGORY_LABELS = {
    "agrarian": "Agricultural Supply Shop",
    "agricultural_supplies": "Agricultural Supply Shop",
    "fertilizer": "Fertilizer & Agri Input Shop",
    "pesticide": "Pesticide & Crop Protection Shop",
    "seeds": "Seed & Agri Store",
    "farm_supply": "Farm Supply Store",
    "garden_centre": "Garden Centre",
    "plant_nursery": "Plant Nursery",
    "chemist": "Chemist / Bio-Input Store",
    "farm": "Farm Store",
    "hardware": "Agri Hardware Store",
    "yes": "Agricultural / Agro Supply Shop",
}


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _query_overpass(lat: float, lng: float, radius_m: int) -> List[Dict[str, Any]]:
    query = f"""
[out:json][timeout:10];
(
  node["shop"~"^(agrarian|agricultural_supplies|fertilizer|pesticide|seeds|farm_supply|garden_centre|plant_nursery)$"](around:{radius_m},{lat},{lng});
  way["shop"~"^(agrarian|agricultural_supplies|fertilizer|pesticide|seeds|farm_supply|garden_centre|plant_nursery)$"](around:{radius_m},{lat},{lng});
  node["name"~"agri|agro|fertilizer|pesticide|krishi|seed|nursery|manure|bio[- ]?fertilizer",i]["shop"](around:{radius_m},{lat},{lng});
  way["name"~"agri|agro|fertilizer|pesticide|krishi|seed|nursery|manure|bio[- ]?fertilizer",i]["shop"](around:{radius_m},{lat},{lng});
);
out center tags 40;
""".strip()

    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={"User-Agent": "NanoAIPlantAssistant/2.0 (College Project)"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=11) as resp:
                if resp.status == 200:
                    payload = json.loads(resp.read().decode("utf-8"))
                    return payload.get("elements", [])
        except Exception:
            continue
    return []


def find_nearby_shops(lat: float, lng: float, radius_m: int = 12000, medicine: str = "") -> Dict[str, Any]:
    radius_m = max(1000, min(int(radius_m), 35000))
    elements = _query_overpass(lat, lng, radius_m)
    searched_radius_km = round(radius_m / 1000.0, 1)

    # Expand search radius once if sparse in smaller towns/villages
    if not elements and radius_m < 25000:
        elements = _query_overpass(lat, lng, 25000)
        searched_radius_km = 25.0

    shops: List[Dict[str, Any]] = []
    seen = set()
    for el in elements:
        tags = el.get("tags") or {}
        name = (tags.get("name") or "").strip()
        if not name:
            continue

        el_lat = el.get("lat")
        el_lng = el.get("lon")
        if el_lat is None or el_lng is None:
            center = el.get("center") or {}
            el_lat = center.get("lat")
            el_lng = center.get("lon")
        if el_lat is None or el_lng is None:
            continue

        key = (name.lower(), round(float(el_lat), 4), round(float(el_lng), 4))
        if key in seen:
            continue
        seen.add(key)

        shop_tag = (tags.get("shop") or "agrarian").lower()
        cat_label = CATEGORY_LABELS.get(shop_tag, f"Shop ({shop_tag.replace('_', ' ').title()})")
        dist_km = _haversine_km(lat, lng, float(el_lat), float(el_lng))

        addr_parts = [
            tags.get("addr:street") or tags.get("addr:full") or "",
            tags.get("addr:suburb") or tags.get("addr:locality") or "",
            tags.get("addr:city") or tags.get("addr:town") or tags.get("addr:village") or "",
            tags.get("addr:postcode") or "",
        ]
        address = ", ".join(p for p in addr_parts if p).strip() or "Address not listed on OpenStreetMap"

        shops.append({
            "name": name,
            "category": cat_label,
            "lat": float(el_lat),
            "lng": float(el_lng),
            "distance_km": round(dist_km, 2),
            "address": address,
            "phone": tags.get("phone") or tags.get("contact:phone") or "",
            "opening_hours": tags.get("opening_hours") or "",
            "directions_url": f"https://www.google.com/maps/dir/?api=1&destination={float(el_lat)},{float(el_lng)}",
            "source": "OpenStreetMap",
        })

    shops.sort(key=lambda s: s["distance_km"])
    shops = shops[:20]

    search_term = (medicine or "").strip()
    maps_query = (
        f"agricultural fertilizer pesticide shop {search_term}"
        if search_term
        else "agricultural fertilizer pesticide seed shop"
    )
    google_maps_url = (
        f"https://www.google.com/maps/search/{urllib.parse.quote_plus(maps_query)}/@{lat:.5f},{lng:.5f},13z"
    )

    return {
        "source": "OpenStreetMap Overpass API (live real data — zero invented shops)",
        "radius_km": searched_radius_km,
        "count": len(shops),
        "medicine_query": search_term,
        "google_maps_search_url": google_maps_url,
        "disclaimer": (
            "Locations come from live OpenStreetMap data. Always call or visit the shop to confirm exact medicine stock, "
            "crop registration, and current agricultural recommendations."
        ),
        "shops": shops,
    }
