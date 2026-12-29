"""
Nano AI Plant Assistant — Real Multi-Engine AI Model Loader & Image Analyzer
Supports (in priority order):
  1) Optional Google Gemini Vision API (if GEMINI_API_KEY is configured in env / backend/.env)
  2) Pre-trained MobileNetV2 ONNX PlantVillage 38-class model (backend/models/plant_disease_model.onnx)
     — runs real neural-network inference locally via onnxruntime with zero API key needed!
  3) Custom TensorFlow/Keras model (backend/models/plant_disease_model.keras or .h5)

Strict AI Honesty Rules:
- Never generates fake disease names or fabricated confidence scores.
- Matches exact preprocessor_config.json and config.json id2label class order.
- Computes genuine objective image quality metrics (Pillow/NumPy) on every upload.
"""

from __future__ import annotations

import base64
import json
import math
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageOps

from leaf_validator import LeafValidator

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
DEFAULT_CONFIDENCE_THRESHOLD = 0.45
MIN_TOP2_MARGIN = 0.08
MAX_NORMALIZED_ENTROPY = 0.72
ONNX_CANDIDATES = ["plant_disease_model.onnx", "model.onnx"]
KERAS_CANDIDATES = ["plant_disease_model.keras", "plant_disease_model.h5", "model.keras", "model.h5"]


def _load_dotenv_if_present() -> None:
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
    except Exception:
        pass


_load_dotenv_if_present()


def _parse_class_label(raw_label: str) -> Tuple[str, str, bool]:
    """Parse both PlantVillage '___' labels and HuggingFace human-readable labels cleanly."""
    text = raw_label.strip()
    lower = text.lower()

    if "___" in text:
        plant_part, disease_part = text.split("___", 1)
        plant_name = plant_part.replace("_", " ").replace(", ", " ").strip().title()
        clean_disease = disease_part.replace("_", " ").strip()
        is_healthy = "healthy" in clean_disease.lower()
        disease_name = "Healthy (No Disease Detected)" if is_healthy else clean_disease.title()
        return plant_name, disease_name, is_healthy

    if lower.startswith("healthy "):
        plant_part = text[8:].strip()
        if plant_part.lower().endswith(" plant"):
            plant_part = plant_part[:-6].strip()
        return plant_part, "Healthy (No Disease Detected)", True

    if " with " in lower:
        idx = lower.index(" with ")
        plant_part = text[:idx].strip()
        disease_part = text[idx + 6:].strip()
        return plant_part, disease_part, False

    known_prefixes = [
        ("Cedar Apple", "Apple"),
        ("Apple", "Apple"),
        ("Tomato", "Tomato"),
        ("Potato", "Potato"),
        ("Corn (Maize)", "Corn (Maize)"),
        ("Grape", "Grape"),
        ("Orange", "Orange"),
        ("Peach", "Peach"),
        ("Bell Pepper", "Bell Pepper"),
        ("Cherry", "Cherry"),
        ("Strawberry", "Strawberry"),
        ("Squash", "Squash"),
    ]
    for prefix, crop in known_prefixes:
        if lower.startswith(prefix.lower()):
            return crop, text, False

    return "Plant Leaf", text, "healthy" in lower


def analyze_image_quality(image_path: Path) -> Dict[str, Any]:
    """Compute genuine objective image quality diagnostics (NOT a disease diagnosis)."""
    with Image.open(image_path) as raw:
        img = ImageOps.exif_transpose(raw).convert("RGB")
        width, height = img.size
        img_format = raw.format or image_path.suffix.lstrip(".").upper()

        sample = img.copy()
        sample.thumbnail((256, 256))
        arr = np.asarray(sample, dtype=np.float32)

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    gray = 0.299 * r + 0.587 * g + 0.114 * b

    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    if gray.shape[0] > 4 and gray.shape[1] > 4:
        lap = (
            -4.0 * gray[1:-1, 1:-1]
            + gray[:-2, 1:-1]
            + gray[2:, 1:-1]
            + gray[1:-1, :-2]
            + gray[1:-1, 2:]
        )
        sharpness = float(np.var(lap))
    else:
        sharpness = 0.0

    total_pixels = float(arr.shape[0] * arr.shape[1])
    green_mask = (g > r * 0.92) & (g > b * 1.05) & (g > 35)
    chlorosis_mask = (r > 130) & (g > 110) & (b < 95) & (np.abs(r - g) < 55)
    brown_mask = (r > 75) & (r < 190) & (g > 40) & (g < 140) & (b < 90) & (r > g * 1.15)

    green_ratio = float(np.sum(green_mask) / total_pixels) * 100.0
    yellow_ratio = float(np.sum(chlorosis_mask) / total_pixels) * 100.0
    brown_ratio = float(np.sum(brown_mask) / total_pixels) * 100.0

    warnings: List[str] = []
    if min(width, height) < 224:
        warnings.append("Low resolution image (<224 px). Capture a closer, higher-resolution photo.")
    if brightness < 55:
        warnings.append("Image appears underexposed/dark. Try natural daylight.")
    elif brightness > 225:
        warnings.append("Image appears very bright. Avoid harsh glare or bright white borders.")
    if sharpness < 100:
        warnings.append("Image may be slightly blurry. Hold the camera steady before capturing.")
    if (green_ratio + yellow_ratio + brown_ratio) < 10:
        warnings.append("Very little plant tissue detected. Crop tightly to a single leaf.")

    quality_score = "Good"
    if len(warnings) >= 2:
        quality_score = "Needs Better Photo"
    elif len(warnings) == 1:
        quality_score = "Fair"

    return {
        "width": width,
        "height": height,
        "format": img_format,
        "mean_brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "sharpness_index": round(sharpness, 1),
        "green_pixel_pct": round(green_ratio, 1),
        "yellow_pixel_pct": round(yellow_ratio, 1),
        "brown_pixel_pct": round(brown_ratio, 1),
        "quality_status": quality_score,
        "quality_warnings": warnings,
        "likely_contains_foliage": bool((green_ratio + yellow_ratio + brown_ratio) >= 10.0),
    }


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals)


class PlantDiseaseModelManager:
    """Real ONNX / Keras / optional Gemini Vision manager."""

    def __init__(self, models_dir: Path = MODELS_DIR):
        self.models_dir = models_dir
        self.engine: str = "none"  # "onnx" | "keras" | "none"
        self.onnx_session = None
        self.onnx_input_name: str = "pixel_values"
        self.keras_model = None
        self.model_path: Optional[Path] = None
        self.labels_path: Optional[Path] = None
        self.classes: List[str] = []
        self.input_size: Tuple[int, int] = (224, 224)
        self.shortest_edge: int = 256
        self.image_mean: Tuple[float, float, float] = (0.5, 0.5, 0.5)
        self.image_std: Tuple[float, float, float] = (0.5, 0.5, 0.5)
        self.rescale_factor: float = 1.0 / 255.0
        self.preprocessing: str = "huggingface_mobilenet_v2"
        self.architecture: str = "Not Loaded"
        self.metrics: Optional[Dict[str, Any]] = None
        self.load_error: Optional[str] = None
        self.onnxruntime_available: bool = False
        self.tensorflow_available: bool = False
        self.leaf_validator = LeafValidator()
        self._attempt_load()

    @property
    def gemini_configured(self) -> bool:
        return bool(os.environ.get("GEMINI_API_KEY", "").strip())

    def _find_file(self, candidates: List[str], exts: Tuple[str, ...]) -> Optional[Path]:
        if not self.models_dir.exists():
            return None
        for name in candidates:
            p = self.models_dir / name
            if p.exists() and p.is_file():
                return p
        for ext in exts:
            found = sorted(self.models_dir.glob(ext))
            if found:
                return found[0]
        return None

    def _load_onnx_configs(self) -> bool:
        cfg_path = self.models_dir / "config.json"
        if cfg_path.exists():
            try:
                cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
                id2label = cfg.get("id2label")
                if isinstance(id2label, dict) and id2label:
                    ordered = sorted(id2label.items(), key=lambda kv: int(kv[0]))
                    self.classes = [str(v) for _, v in ordered]
                    self.labels_path = cfg_path
            except Exception as exc:
                self.load_error = f"Failed reading config.json: {exc}"
                return False

        pre_path = self.models_dir / "preprocessor_config.json"
        if pre_path.exists():
            try:
                pre = json.loads(pre_path.read_text(encoding="utf-8"))
                crop = pre.get("crop_size", {})
                if isinstance(crop, dict) and crop.get("width") and crop.get("height"):
                    self.input_size = (int(crop["width"]), int(crop["height"]))
                size = pre.get("size", {})
                if isinstance(size, dict) and size.get("shortest_edge"):
                    self.shortest_edge = int(size["shortest_edge"])
                if isinstance(pre.get("image_mean"), list) and len(pre["image_mean"]) == 3:
                    self.image_mean = tuple(float(x) for x in pre["image_mean"])  # type: ignore
                if isinstance(pre.get("image_std"), list) and len(pre["image_std"]) == 3:
                    self.image_std = tuple(float(x) for x in pre["image_std"])  # type: ignore
                if pre.get("rescale_factor"):
                    self.rescale_factor = float(pre["rescale_factor"])
            except Exception:
                pass
        return bool(self.classes)

    def _load_keras_labels(self) -> bool:
        for p in (self.models_dir / "class_labels.json", BASE_DIR / "class_labels.json"):
            if p.exists():
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and isinstance(data.get("classes"), list) and data["classes"]:
                        self.classes = [str(c) for c in data["classes"]]
                        self.labels_path = p
                        self.preprocessing = str(data.get("preprocessing", "mobilenet_v2"))
                        return True
                except Exception as exc:
                    self.load_error = f"Failed reading {p.name}: {exc}"
        return False

    def _attempt_load(self) -> None:
        self.engine = "none"
        self.onnx_session = None
        self.keras_model = None
        self.model_path = None
        self.load_error = None

        # 1) Try pre-trained ONNX model first (fast, lightweight, works natively on Python 3.13)
        onnx_file = self._find_file(ONNX_CANDIDATES, ("*.onnx",))
        if onnx_file:
            try:
                import onnxruntime as ort  # type: ignore
                self.onnxruntime_available = True
                if not self._load_onnx_configs():
                    self._load_keras_labels()
                if not self.classes:
                    self.load_error = "ONNX model found, but config.json / class_labels.json is missing."
                else:
                    sess = ort.InferenceSession(str(onnx_file), providers=["CPUExecutionProvider"])
                    self.onnx_session = sess
                    self.onnx_input_name = sess.get_inputs()[0].name
                    self.model_path = onnx_file
                    self.engine = "onnx"
                    self.architecture = "MobileNetV2 (PlantVillage 38-Class ONNX)"
                    self.preprocessing = "huggingface_mobilenet_v2"
                    self.load_error = None
                    return
            except ImportError:
                self.onnxruntime_available = False
                self.load_error = "ONNX model found, but onnxruntime is not installed. Run: py -3.13 -m pip install --user onnxruntime"
            except Exception as exc:
                self.load_error = f"Failed to load ONNX model: {exc}"

        # 2) Fallback: Try TensorFlow / Keras model
        keras_file = self._find_file(KERAS_CANDIDATES, ("*.keras", "*.h5"))
        if keras_file:
            self._load_keras_labels()
            try:
                import tensorflow as tf  # type: ignore
                self.tensorflow_available = True
                loaded = tf.keras.models.load_model(str(keras_file))
                self.keras_model = loaded
                self.model_path = keras_file
                self.engine = "keras"
                self.architecture = "TensorFlow/Keras MobileNetV2"
                self.load_error = None
                return
            except ImportError:
                self.tensorflow_available = False
                if not self.load_error:
                    self.load_error = f"Model file '{keras_file.name}' found, but TensorFlow is not installed."
            except Exception as exc:
                self.load_error = f"Failed to load Keras model '{keras_file.name}': {exc}"

        if not self.load_error:
            self.load_error = (
                "No trained model found in backend/models/. "
                "Place plant_disease_model.onnx (+ config.json) or plant_disease_model.keras in backend/models/."
            )

    @property
    def is_loaded(self) -> bool:
        return self.engine in ("onnx", "keras") or self.gemini_configured

    def reload(self) -> Dict[str, Any]:
        _load_dotenv_if_present()
        self._attempt_load()
        return self.status()

    def status(self) -> Dict[str, Any]:
        active_engine = "gemini+onnx" if (self.gemini_configured and self.engine != "none") else (
            "gemini" if self.gemini_configured else self.engine
        )
        return {
            "model_loaded": self.is_loaded,
            "engine": active_engine,
            "gemini_configured": self.gemini_configured,
            "model_file": self.model_path.name if self.model_path else ("Gemini Vision API" if self.gemini_configured else None),
            "architecture": self.architecture if self.engine != "none" else ("Google Gemini Vision" if self.gemini_configured else None),
            "input_size": list(self.input_size),
            "preprocessing": self.preprocessing,
            "num_classes": len(self.classes) if self.classes else 38,
            "labels_file": str(self.labels_path.name) if self.labels_path else None,
            "onnxruntime_available": self.onnxruntime_available,
            "leaf_gate_loaded": self.leaf_validator.gate_model_loaded,
            "tensorflow_available": self.tensorflow_available,
            "confidence_threshold": DEFAULT_CONFIDENCE_THRESHOLD,
            "supported_crops": [
                "Apple", "Blueberry", "Cherry", "Corn (Maize)", "Grape", "Orange",
                "Peach", "Bell Pepper", "Potato", "Raspberry", "Soybean", "Squash",
                "Strawberry", "Tomato",
            ],
            "status_message": (
                f"2-Stage AI Active: {'ImageNet Leaf Gate + ' if self.leaf_validator.gate_model_loaded else ''}{self.architecture} ({len(self.classes)} classes)"
                + (" + Google Gemini Vision" if self.gemini_configured else "")
                if self.engine != "none"
                else ("Google Gemini Vision API active" if self.gemini_configured else self.load_error)
            ),
        }

    def _preprocess_onnx(self, image_path: Path) -> np.ndarray:
        """Exact HuggingFace MobileNetV2FeatureExtractor pipeline (resize shortest edge -> center crop -> normalize)."""
        with Image.open(image_path) as raw:
            img = ImageOps.exif_transpose(raw).convert("RGB")
            w, h = img.size
            short = min(w, h)
            if short > 0:
                scale = self.shortest_edge / float(short)
                new_w = max(self.input_size[0], int(round(w * scale)))
                new_h = max(self.input_size[1], int(round(h * scale)))
                img = img.resize((new_w, new_h), Image.Resampling.BILINEAR)
            cw, ch = self.input_size
            left = (img.width - cw) // 2
            top = (img.height - ch) // 2
            img = img.crop((left, top, left + cw, top + ch))
            arr = np.asarray(img, dtype=np.float32) * self.rescale_factor

        mean = np.asarray(self.image_mean, dtype=np.float32)
        std = np.asarray(self.image_std, dtype=np.float32)
        arr = (arr - mean) / std
        arr = np.transpose(arr, (2, 0, 1))  # HWC -> CHW
        return np.expand_dims(arr, axis=0)

    def _preprocess_keras(self, image_path: Path) -> np.ndarray:
        with Image.open(image_path) as raw:
            img = ImageOps.exif_transpose(raw).convert("RGB").resize(self.input_size, Image.Resampling.BILINEAR)
            arr = np.asarray(img, dtype=np.float32)
        if self.preprocessing == "mobilenet_v2":
            arr = (arr / 127.5) - 1.0
        elif self.preprocessing == "rescale_0_1":
            arr = arr / 255.0
        return np.expand_dims(arr, axis=0)

    def _predict_with_gemini(self, image_path: Path, quality: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            return None

        mime = "image/jpeg"
        ext = image_path.suffix.lower()
        if ext == ".png":
            mime = "image/png"
        elif ext == ".webp":
            mime = "image/webp"

        img_b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
        prompt = (
            "You are an expert plant pathologist and agronomist. Analyze this uploaded leaf/plant photograph honestly. "
            "Do NOT invent a disease if it is not a plant leaf or if the image is too blurry/unclear. "
            "Return ONLY valid JSON with these exact keys:\n"
            "{\n"
            '  "is_leaf": true/false,\n'
            '  "plant_name": "Common plant name (or Unknown)",\n'
            '  "disease_name": "Specific likely disease/disorder or Healthy (No Disease Detected) or Uncertain",\n'
            '  "is_healthy": true/false,\n'
            '  "confidence": 0-100 number (honest visual confidence estimate),\n'
            '  "affected_parts": "Which parts of the plant are affected",\n'
            '  "impact": "How this disease impacts growth and yield",\n'
            '  "symptoms": ["visible symptom 1", "visible symptom 2"],\n'
            '  "prevention": ["practical prevention 1", "prevention 2", "prevention 3"],\n'
            '  "treatments": ["cultural/biological/organic/conventional reference 1", "..."],\n'
            '  "medicines_note": "Safe medicine guidance (active ingredient category only; NO invented pesticide dosage; advise checking product label & KVK)",\n'
            '  "action_plan": ["step 1", "step 2", "step 3", "step 4"]\n'
            "}"
        )

        body = json.dumps({
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime, "data": img_b64}},
                ]
            }],
            "generationConfig": {"response_mime_type": "application/json", "temperature": 0.2},
        }).encode("utf-8")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        text = payload["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)

        conf = float(parsed.get("confidence", 0))
        is_leaf = bool(parsed.get("is_leaf", True))
        is_healthy = bool(parsed.get("is_healthy", False))
        is_uncertain = (not is_leaf) or conf < 50

        return {
            "status": "uncertain" if is_uncertain else "success",
            "model_loaded": True,
            "engine": "gemini",
            "raw_label": f"{parsed.get('plant_name', 'Unknown')} — {parsed.get('disease_name', 'Uncertain')}",
            "plant_name": str(parsed.get("plant_name", "Unknown Plant")),
            "disease_name": str(parsed.get("disease_name", "Uncertain")),
            "is_healthy": is_healthy,
            "classification": "Uncertain" if is_uncertain else ("Healthy" if is_healthy else "Diseased"),
            "confidence": round(conf, 1),
            "confidence_threshold": 50.0,
            "uncertain_reasons": ["Image does not clearly show a plant leaf or visual confidence is below 50%."] if is_uncertain else [],
            "top_predictions": [{
                "raw_label": str(parsed.get("disease_name", "Uncertain")),
                "plant_name": str(parsed.get("plant_name", "Unknown")),
                "disease_name": str(parsed.get("disease_name", "Uncertain")),
                "is_healthy": is_healthy,
                "confidence": round(conf, 1),
            }],
            "image_quality": quality,
            "gemini_guidance": {
                "affected_parts": parsed.get("affected_parts"),
                "impact": parsed.get("impact"),
                "symptoms": parsed.get("symptoms"),
                "prevention": parsed.get("prevention"),
                "treatments": parsed.get("treatments"),
                "medicines_note": parsed.get("medicines_note"),
                "action_plan": parsed.get("action_plan"),
            },
            "model_info": {
                "model_file": "Google Gemini 2.5 Flash Vision API",
                "architecture": "Online Multimodal Vision AI",
                "num_classes": "Open-vocabulary (online)",
            },
        }

    def predict(self, image_path: Path, threshold: float = DEFAULT_CONFIDENCE_THRESHOLD) -> Dict[str, Any]:
        quality = analyze_image_quality(image_path)

        # ---- STAGE 1: Real Non-Leaf / Human Face / Paper / Screenshot / Object Gate ----
        gate = self.leaf_validator.validate(image_path)
        if not gate["is_leaf"]:
            return {
                "status": "not_a_leaf",
                "is_leaf": False,
                "model_loaded": True,
                "engine": "imagenet_gate",
                "raw_label": None,
                "reason_code": gate["reason_code"],
                "title": gate["title"],
                "message": gate["message"],
                "plant_name": "Not a Plant Leaf",
                "disease_name": "Please Scan Properly",
                "is_healthy": False,
                "classification": "Invalid Image",
                "confidence": None,
                "top_predictions": [],
                "imagenet_top5": gate.get("imagenet_top5", []),
                "image_quality": quality,
                "model_info": {
                    "model_file": "imagenet_gate.onnx" if gate.get("gate_model_loaded") else "CV Leaf Validator",
                    "architecture": "Stage-1 Non-Leaf Gate (ImageNet MobileNetV2 + CV Checks)",
                    "num_classes": 1000 if gate.get("gate_model_loaded") else "CV rules",
                },
            }

        # Prefer online Gemini Vision if the user explicitly configured a Gemini API key
        if self.gemini_configured:
            try:
                gem_res = self._predict_with_gemini(image_path, quality)
                if gem_res:
                    return gem_res
            except Exception as exc:
                print(f"[WARN] Gemini Vision fallback to local model: {exc}")

        if self.engine == "none":
            return {
                "status": "model_unavailable",
                "model_loaded": False,
                "message": (
                    "No trained plant disease model is currently loaded on the server. "
                    "To uphold scientific honesty, no disease name or confidence score has been invented."
                ),
                "setup_hint": self.load_error,
                "image_quality": quality,
            }

        # ---- STAGE 2: Plant Disease Neural Network Inference ----
        if self.engine == "onnx" and self.onnx_session is not None:
            batch = self._preprocess_onnx(image_path)
            raw_out = self.onnx_session.run(None, {self.onnx_input_name: batch})[0]
            raw_preds = np.asarray(raw_out[0], dtype=np.float64)
        else:
            batch = self._preprocess_keras(image_path)
            raw_preds = np.asarray(self.keras_model.predict(batch, verbose=0)[0], dtype=np.float64)

        if np.any(raw_preds < 0) or not (0.98 <= float(np.sum(raw_preds)) <= 1.02):
            probs = _softmax(raw_preds)
        else:
            probs = raw_preds

        top_indices = np.argsort(probs)[::-1][:5]
        top_k = []
        for idx in top_indices:
            raw_lbl = self.classes[int(idx)]
            p_name, d_name, is_h = _parse_class_label(raw_lbl)
            top_k.append({
                "raw_label": raw_lbl,
                "plant_name": p_name,
                "disease_name": d_name,
                "is_healthy": bool(is_h),
                "confidence": round(float(probs[int(idx)]) * 100.0, 2),
            })

        best_idx = int(top_indices[0])
        second_idx = int(top_indices[1]) if len(top_indices) > 1 else best_idx
        best_prob = float(probs[best_idx])
        second_prob = float(probs[second_idx]) if second_idx != best_idx else 0.0
        margin = best_prob - second_prob

        best_raw = self.classes[best_idx]
        plant_name, disease_name, is_healthy = _parse_class_label(best_raw)

        safe_probs = np.clip(probs, 1e-12, 1.0)
        entropy = float(-np.sum(safe_probs * np.log(safe_probs)))
        max_entropy = math.log(max(len(probs), 2))
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0.0

        uncertain_reasons: List[str] = []
        if best_prob < threshold:
            uncertain_reasons.append(
                f"Confidence ({best_prob * 100:.1f}%) is below our reliability threshold ({threshold * 100:.0f}%). "
                "This may be a plant species outside our 14 supported crops, or the leaf photo needs better framing."
            )
        if margin < MIN_TOP2_MARGIN:
            uncertain_reasons.append(
                f"The AI's top two guesses are too close ({best_prob * 100:.1f}% vs {second_prob * 100:.1f}%)."
            )
        if normalized_entropy > MAX_NORMALIZED_ENTROPY:
            uncertain_reasons.append(
                "Prediction probabilities are spread across too many classes (ambiguous or unsupported plant species)."
            )

        is_uncertain = len(uncertain_reasons) > 0

        return {
            "status": "uncertain" if is_uncertain else "success",
            "is_leaf": True,
            "model_loaded": True,
            "engine": self.engine,
            "raw_label": None if is_uncertain else best_raw,
            "plant_name": "Unconfirmed Plant" if is_uncertain else plant_name,
            "disease_name": "Unable to Confirm Reliably — Please Scan Properly" if is_uncertain else disease_name,
            "is_healthy": False if is_uncertain else is_healthy,
            "classification": "Uncertain" if is_uncertain else ("Healthy" if is_healthy else "Diseased"),
            "confidence": round(best_prob * 100.0, 2),
            "confidence_threshold": round(threshold * 100.0, 1),
            "top2_margin": round(margin * 100.0, 1),
            "normalized_entropy": round(normalized_entropy, 3),
            "uncertain_reasons": uncertain_reasons,
            "top_predictions": top_k,
            "image_quality": quality,
            "imagenet_top5": gate.get("imagenet_top5", []),
            "model_info": {
                "model_file": self.model_path.name if self.model_path else None,
                "architecture": f"2-Stage: ImageNet Gate + {self.architecture}" if gate.get("gate_model_loaded") else self.architecture,
                "num_classes": len(self.classes),
            },
        }
