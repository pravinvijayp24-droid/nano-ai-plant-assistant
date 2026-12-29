"""
Nano AI Plant Assistant — FastAPI Backend Server
Serves REST API endpoints + static frontend assets from ../frontend.
Run from backend/:
    uvicorn app:app --host 127.0.0.1 --port 8000 --reload
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, File, Header, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database as db
from knowledge_base import (
    REGIONAL_REFERENCE_DATA,
    assess_leaf_tissue_condition,
    assess_sensor_stress,
    build_online_references,
    get_disease_profile,
    get_recommended_medicines,
)
from model_loader import PlantDiseaseModelManager
from nearby_shops import find_nearby_shops

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
DATA_DIR = Path(os.environ.get("DATA_DIR", str(BASE_DIR)))
UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB

app = FastAPI(
    title="Nano AI Plant Assistant API",
    description="AI-powered plant health detection, agricultural knowledge, and nano-sensor assessment API.",
    version="1.1.0",
)

allowed_origins_env = os.environ.get("ALLOWED_ORIGINS", "*").strip()
allowed_origins = [o.strip() for o in allowed_origins_env.split(",") if o.strip()] if allowed_origins_env != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False if allowed_origins == ["*"] else True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception):
    # Log full error server-side without leaking sensitive details/tracebacks to clients
    print(f"[ERROR] {request.method} {request.url.path}: {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again."},
    )


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)

db.init_db()
model_manager = PlantDiseaseModelManager()

# Serve uploaded leaf images and frontend static files
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")
if (FRONTEND_DIR / "css").exists():
    app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
if (FRONTEND_DIR / "js").exists():
    app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")
if (FRONTEND_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")
if (FRONTEND_DIR / "icons").exists():
    app.mount("/icons", StaticFiles(directory=str(FRONTEND_DIR / "icons")), name="icons")


@app.get("/manifest.json", include_in_schema=False)
def serve_manifest():
    manifest_path = FRONTEND_DIR / "manifest.json"
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail="manifest.json not found.")
    return FileResponse(
        str(manifest_path),
        media_type="application/manifest+json",
        headers={"Cache-Control": "no-cache"},
    )


@app.get("/service-worker.js", include_in_schema=False)
def serve_service_worker():
    sw_path = FRONTEND_DIR / "service-worker.js"
    if not sw_path.exists():
        raise HTTPException(status_code=404, detail="service-worker.js not found.")
    return FileResponse(
        str(sw_path),
        media_type="application/javascript",
        headers={
            "Service-Worker-Allowed": "/",
            "Cache-Control": "no-cache, no-store, must-revalidate",
        },
    )


class RegisterPayload(BaseModel):
    name: str = Field(default="", max_length=80)
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=5, max_length=128)


class LoginPayload(BaseModel):
    email: str
    password: str


class ResetPasswordPayload(BaseModel):
    email: str = Field(..., min_length=5, max_length=120)
    new_password: str = Field(..., min_length=5, max_length=128)


class SensorPayload(BaseModel):
    node_id: str = Field(default="NANO-NODE-01", max_length=40)
    soil_moisture: float = Field(..., ge=0, le=100)
    temperature: float = Field(..., ge=-20, le=65)
    humidity: float = Field(..., ge=0, le=100)
    soil_ph: float = Field(..., ge=0, le=14)
    light_lux: float = Field(default=0, ge=0, le=200000)
    is_demo: bool = False


class ActivityPayload(BaseModel):
    action: str = Field(..., max_length=60)
    detail: str = Field(..., max_length=160)


def _extract_token(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1].strip()
    return authorization.strip()


@app.get("/")
def serve_index():
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        return JSONResponse({"message": "Nano AI Plant Assistant API running. Frontend not found."})
    return FileResponse(str(index_path))


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "online",
        "service": "Nano AI Plant Assistant API",
        "version": "1.0.0",
        "database": "sqlite_connected",
        "model": model_manager.status(),
    }


@app.post("/api/model/reload")
def reload_model() -> Dict[str, Any]:
    return {"status": "reloaded", "model": model_manager.reload()}


@app.post("/predict")
async def predict_leaf(
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="Please upload a valid leaf image file.")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{ext}'. Allowed formats: JPG, JPEG, PNG, WEBP.",
        )

    if file.content_type and file.content_type.lower() not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported content type '{file.content_type}'. Upload a JPG, PNG, or WEBP image.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 10 MB size limit. Please upload a smaller leaf image.",
        )

    safe_name = f"leaf_{uuid.uuid4().hex}{ext}"
    saved_path = UPLOADS_DIR / safe_name
    saved_path.write_bytes(content)
    image_url = f"/uploads/{safe_name}"

    # Verify image can actually be decoded by Pillow
    try:
        raw_result = model_manager.predict(saved_path)
    except Exception as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Uploaded file is not a valid readable image: {exc}")

    # Resolve optional logged-in user
    token = _extract_token(authorization)
    user = db.get_session_user(token) if token else None
    user_id = user["id"] if user else None

    if not raw_result.get("model_loaded"):
        report = {
            "status": "model_unavailable",
            "model_loaded": False,
            "disclaimer": "AI disease model is not loaded on this server. Only real image quality metrics were computed — NO disease diagnosis was made.",
            "message": raw_result["message"],
            "setup_hint": raw_result.get("setup_hint"),
            "image_quality": raw_result["image_quality"],
            "action_plan": [
                "Train or place a valid PlantVillage-compatible model inside backend/models/plant_disease_model.keras.",
                "Ensure backend/models/class_labels.json matches your model output class order.",
                "Restart the backend server (or call POST /api/model/reload) to enable real AI predictions.",
                "Meanwhile, inspect your uploaded photo quality metrics above to ensure clear leaf framing.",
            ],
        }
        saved_record = db.save_scan(
            image_filename=safe_name,
            image_url=image_url,
            plant_name="Awaiting AI Model",
            disease_name="Model Not Loaded (No Prediction)",
            classification="Pending Model",
            confidence=None,
            model_loaded=False,
            raw_label=None,
            report=report,
            user_id=user_id,
        )
        return {**report, "scan_id": saved_record["id"], "image_url": image_url, "created_at": saved_record["created_at"]}

    # Enrich prediction with strict safety gating:
    # NEVER show disease guesses or medicines for non-leaf or low-confidence images!
    plant_name = raw_result["plant_name"]
    disease_name = raw_result["disease_name"]
    is_healthy = raw_result["is_healthy"]
    status = raw_result["status"]
    is_not_leaf = status == "not_a_leaf"
    is_uncertain = status == "uncertain"
    gemini_g = raw_result.get("gemini_guidance")

    if is_not_leaf:
        report = {
            **raw_result,
            "is_leaf": False,
            "disclaimer": "This image was rejected because it does not appear to be a valid plant leaf. No disease diagnosis or medicine is provided.",
            "affected_parts": "",
            "impact": "",
            "symptoms": [],
            "prevention": [],
            "treatments": [],
            "medicines_note": "",
            "recommended_medicines": [],
            "online_references": {},
            "action_plan": [
                "Hold one clear plant leaf directly in front of the camera (fill most of the frame).",
                "Use natural daylight — avoid dark rooms, harsh glare, or blurry motion.",
                "Do NOT scan human faces, hands, white paper, books, computer screens, or screenshots.",
                "Re-upload a clean close-up photo of the affected leaf surface and tap ANALYSE WITH AI.",
            ],
        }
    elif is_uncertain:
        # Real leaf PASSED Stage-1 non-leaf gate (so NOT a human face, paper, or object!),
        # but exact species is outside the 14 PlantVillage lab crops or confidence was low.
        # Give an HONEST visual tissue screening based strictly on real measured pixel ratios
        # (never inventing a fake species like Apple or Strawberry!).
        iq = raw_result.get("image_quality") or {}
        tissue = assess_leaf_tissue_condition(iq)
        report = {
            **raw_result,
            "is_leaf": True,
            "status": "visual_screening",
            "plant_name": "Plant Leaf (Species Outside Built-In 14 Crops)",
            "disease_name": tissue["condition_title"],
            "classification": tissue["classification"],
            "disclaimer": (
                "Visual foliage screening ONLY — exact plant species could not be matched confidently "
                "against our 14 built-in PlantVillage crops (so no fake species name like Apple or Strawberry is shown). "
                "Measured green/yellow/brown tissue ratios and safe general preventive guidance are shown below."
            ),
            "affected_parts": tissue["affected_parts"],
            "impact": tissue["impact"],
            "symptoms": tissue["symptoms"],
            "prevention": tissue["prevention"],
            "treatments": tissue["treatments"],
            "medicines_note": tissue["medicines_note"],
            "recommended_medicines": tissue["recommended_medicines"],
            "find_shops_keyword": tissue["find_shops_keyword"],
            "online_references": {
                "search_links": [
                    {
                        "label": "Google Search — Leaf Browning / Yellowing Care",
                        "url": "https://www.google.com/search?q=plant+leaf+brown+yellow+spots+safe+organic+treatment+ICAR+TNAU",
                    },
                    {
                        "label": "Consult Nearest KVK Plant Clinic",
                        "url": "https://www.google.com/search?q=nearest+Krishi+Vigyan+Kendra+plant+disease+clinic+India",
                    },
                ],
                "wikipedia_summary": None,
                "wikipedia_url": None,
            },
            "action_plan": tissue["action_plan"],
        }
    elif gemini_g:
        kb = get_disease_profile(disease_name, is_healthy)
        recommended_meds = get_recommended_medicines(disease_name, is_healthy)
        online_refs = build_online_references(plant_name, disease_name, is_healthy)
        shop_keyword = recommended_meds[0]["name"].split("(")[0].strip() if recommended_meds else ""
        report = {
            **raw_result,
            "is_leaf": True,
            "disclaimer": "Preliminary online AI screening result (Google Gemini Vision) — NOT a confirmed lab diagnosis. Verify with an agricultural expert before chemical interventions.",
            "affected_parts": gemini_g.get("affected_parts") or kb["affected_parts"],
            "impact": gemini_g.get("impact") or kb["impact"],
            "symptoms": gemini_g.get("symptoms") or kb["symptoms"],
            "prevention": gemini_g.get("prevention") or kb["prevention"],
            "treatments": gemini_g.get("treatments") or kb["treatments"],
            "medicines_note": gemini_g.get("medicines_note") or kb["medicines_note"],
            "action_plan": gemini_g.get("action_plan") or kb["action_plan"],
            "recommended_medicines": recommended_meds,
            "find_shops_keyword": shop_keyword,
            "online_references": online_refs,
        }
    else:
        kb = get_disease_profile(disease_name, is_healthy)
        recommended_meds = get_recommended_medicines(disease_name, is_healthy)
        online_refs = build_online_references(plant_name, disease_name, is_healthy)
        shop_keyword = recommended_meds[0]["name"].split("(")[0].strip() if recommended_meds else ""
        report = {
            **raw_result,
            "is_leaf": True,
            "disclaimer": "Preliminary AI-assisted screening result — NOT a confirmed laboratory or agronomic diagnosis. Consult a qualified agricultural expert before major chemical interventions.",
            "affected_parts": kb["affected_parts"],
            "impact": kb["impact"],
            "symptoms": kb["symptoms"],
            "prevention": kb["prevention"],
            "treatments": kb["treatments"],
            "medicines_note": kb["medicines_note"],
            "action_plan": kb["action_plan"],
            "recommended_medicines": recommended_meds,
            "find_shops_keyword": shop_keyword,
            "online_references": online_refs,
        }

    saved_record = db.save_scan(
        image_filename=safe_name,
        image_url=image_url,
        plant_name=report.get("plant_name", raw_result.get("plant_name", "Unknown")),
        disease_name=report.get("disease_name", disease_name),
        classification=report.get("classification", raw_result.get("classification", "Uncertain")),
        confidence=raw_result.get("confidence"),
        model_loaded=True,
        raw_label=raw_result.get("raw_label"),
        report=report,
        user_id=user_id,
    )
    return {**report, "scan_id": saved_record["id"], "image_url": image_url, "created_at": saved_record["created_at"]}


@app.get("/api/history")
def get_history(search: str = Query(default=""), status: str = Query(default="all")) -> Dict[str, Any]:
    return {"items": db.list_scans(search=search, filter_status=status)}


@app.get("/api/history/{scan_id}")
def get_history_item(scan_id: int) -> Dict[str, Any]:
    item = db.get_scan(scan_id)
    if not item:
        raise HTTPException(status_code=404, detail="Scan record not found.")
    return item


@app.delete("/api/history/{scan_id}")
def delete_history_item(scan_id: int) -> Dict[str, Any]:
    filename = db.delete_scan(scan_id)
    if filename is None:
        raise HTTPException(status_code=404, detail="Scan record not found.")
    (UPLOADS_DIR / filename).unlink(missing_ok=True)
    return {"deleted": True, "id": scan_id}


@app.get("/api/plants")
def list_plants(search: str = Query(default=""), category: str = Query(default="All")) -> Dict[str, Any]:
    return {"items": db.get_plants(search=search, category=category)}


@app.get("/api/medicines")
def list_medicines(search: str = Query(default=""), category: str = Query(default="All")) -> Dict[str, Any]:
    return {"items": db.get_treatments(category=category, search=search)}


@app.get("/api/disease-map")
def get_disease_map() -> Dict[str, Any]:
    return {
        "data_type": "reference_educational_profiles",
        "disclaimer": "These markers show regional historical crop-disease reference profiles from agricultural institutions — NOT live disease outbreak reports.",
        "regions": REGIONAL_REFERENCE_DATA,
    }


@app.get("/api/nearby-shops")
def get_nearby_shops(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
    radius: int = Query(default=12000, ge=1000, le=35000),
    medicine: str = Query(default=""),
) -> Dict[str, Any]:
    return find_nearby_shops(lat=lat, lng=lng, radius_m=radius, medicine=medicine)


@app.get("/api/sensors")
def get_sensors() -> Dict[str, Any]:
    readings = db.list_sensor_readings(limit=48)
    latest = readings[-1] if readings else None
    is_demo = all(bool(r.get("is_demo", 1)) for r in readings) if readings else True
    stress = (
        assess_sensor_stress(
            moisture=float(latest["soil_moisture"]),
            temp=float(latest["temperature"]),
            humidity=float(latest["humidity"]),
            ph=float(latest["soil_ph"]),
        )
        if latest
        else None
    )
    return {
        "is_demo_data": is_demo,
        "notice": (
            "Demonstration sensor readings shown (no physical IoT hardware connected). Post real JSON data to POST /api/sensors to switch to live hardware mode."
            if is_demo
            else "Live sensor data received via REST API."
        ),
        "latest": latest,
        "stress_assessment": stress,
        "history": readings,
    }


@app.post("/api/sensors")
def post_sensor_reading(payload: SensorPayload) -> Dict[str, Any]:
    saved = db.add_sensor_reading(
        node_id=payload.node_id,
        soil_moisture=payload.soil_moisture,
        temperature=payload.temperature,
        humidity=payload.humidity,
        soil_ph=payload.soil_ph,
        light_lux=payload.light_lux,
        is_demo=payload.is_demo,
    )
    stress = assess_sensor_stress(
        moisture=payload.soil_moisture,
        temp=payload.temperature,
        humidity=payload.humidity,
        ph=payload.soil_ph,
    )
    return {"saved": saved, "stress_assessment": stress}


@app.get("/api/stats")
def get_stats() -> Dict[str, Any]:
    model_status = model_manager.status()
    stats = db.get_stats(supported_classes=model_status["num_classes"])
    return {**stats, "model_loaded": model_status["model_loaded"]}


@app.post("/api/activity")
def post_activity(payload: ActivityPayload) -> Dict[str, Any]:
    db.log_activity(payload.action, payload.detail)
    return {"logged": True}


@app.post("/api/auth/register")
def register(payload: RegisterPayload) -> Dict[str, Any]:
    try:
        clean_name = payload.name.strip() or payload.email.split("@")[0].replace(".", " ").title() or "Farmer"
        return db.create_user(clean_name, payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.post("/api/auth/login")
def login(payload: LoginPayload) -> Dict[str, Any]:
    result = db.login_user(payload.email, payload.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return result


@app.get("/api/auth/me")
def me(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    token = _extract_token(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated.")
    user = db.get_session_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Session expired.")
    return {"user": user}


@app.post("/api/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    token = _extract_token(authorization)
    if token:
        db.delete_session(token)
    return {"logged_out": True}


@app.post("/api/auth/reset-password")
def reset_password(payload: ResetPasswordPayload) -> Dict[str, Any]:
    return db.reset_user_password(payload.email, payload.new_password)
