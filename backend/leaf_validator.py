"""
Nano AI Plant Assistant — Stage-1 Real Non-Leaf / Object / Face / Paper Validator
Combines:
  1) Real ImageNet 1000-class MobileNetV2 ONNX classifier (backend/models/imagenet_gate.onnx)
  2) Computer-vision YCbCr human skin-tone detector
  3) White paper / blank wall / document / screenshot UI detector
  4) Botanical foliage coverage (global + center crop) & image quality checks

Purpose:
  Ensure human faces, hands, white paper, documents, screenshots, phones, walls,
  and non-plant objects are REJECTED immediately with ZERO disease predictions
  and ZERO medicine recommendations.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
GATE_MODEL_PATH = MODELS_DIR / "imagenet_gate.onnx"
GATE_LABELS_PATH = MODELS_DIR / "imagenet_classes.txt"

# ImageNet classes strongly consistent with plant leaves, crops, foliage, produce, or field context
BOTANICAL_KEYWORDS = (
    "leaf", "plant", "fern", "moss", "ivy", "vine", "creeper", "tree", "bush",
    "shrub", "herb", "flower", "blossom", "daisy", "rose", "lily", "tulip",
    "orchid", "poppy", "sunflower", "lotus", "clover", "dandelion", "thistle",
    "broccoli", "cabbage", "cauliflower", "cucumber", "courgette", "zucchini",
    "squash", "pumpkin", "pepper", "bell pepper", "tomato", "potato", "corn",
    "maize", "bean", "pea", "pod", "strawberry", "apple", "grape", "orange",
    "lemon", "lime", "peach", "cherry", "fig", "pomegranate", "banana", "pineapple",
    "artichoke", "cardoon", "rapeseed", "hay", "acorn", "buckeye", "hip",
    "custard apple", "jackfruit", "mushroom", "fungus", "agaric", "bolete",
    "cornfield", "greenhouse", "garden", "pot", "flowerpot", "planter",
    "caterpillar", "mantis", "grasshopper", "cricket", "ladybug", "beetle",
    "weevil", "butterfly", "monarch", "admiral", "ringlet", "cabbage butterfly",
    "sulphur butterfly", "lycaenid", "bee", "ant", "snail", "slug", "leafhopper",
    "cicada", "lacewing", "dragonfly", "stick insect", "earthstar", "stinkhorn",
    "hen-of-the-woods", "coral fungus", "gyromitra", "morel", "stump", "bark",
    "ear", "sorrel", "spinach", "lettuce", "kale", "okra", "eggplant", "aubergine",
)

HUMAN_KEYWORDS = (
    "person", "face", "groom", "bride", "scuba diver", "basketball player",
    "baseball player", "jersey", "sweatshirt", "trench coat", "suit", "lab coat",
    "kimono", "abaya", "bikini", "maillot", "brassiere", "wig", "sunglass",
    "mask", "oxygen mask", "gas mask", "ski mask", "lipstick", "face powder",
    "lotion", "beard", "neck brace", "bow tie", "windsor tie", "sarong",
    "cardigan", "poncho", "jean", "pajama", "robe", "cloak", "hood", "bonnet",
    "hair slide", "hair spray", "shower cap", "band aid", "hand blower",
    "diaper", "apron", "academic gown", "vestment", "fur coat", "t-shirt",
)

PAPER_SCREEN_KEYWORDS = (
    "envelope", "book", "comic", "binder", "notebook", "menu", "crossword",
    "packet", "carton", "web site", "website", "monitor", "screen", "television",
    "laptop", "desktop computer", "cellular telephone", "mobile phone", "smartphone",
    "ipod", "tablet", "scoreboard", "street sign", "traffic light", "letter opener",
    "newspaper", "magazine", "paper towel", "toilet tissue", "napkin", "handkerchief",
    "receipt", "bill", "document", "chart", "whiteboard", "blackboard", "poster",
    "printer", "typewriter", "keyboard", "mouse", "remote control", "oscilloscope",
)


def _softmax(x: np.ndarray) -> np.ndarray:
    shifted = x - np.max(x)
    e = np.exp(shifted)
    return e / np.sum(e)


def _matches_any(label: str, keywords: Tuple[str, ...]) -> bool:
    low = label.lower()
    return any(k in low for k in keywords)


class LeafValidator:
    """Stage-1 gate verifying that an uploaded image actually depicts a plant leaf."""

    def __init__(self) -> None:
        self.session = None
        self.input_name = "input"
        self.classes: List[str] = []
        self._load()

    def _load(self) -> None:
        if not GATE_MODEL_PATH.exists() or not GATE_LABELS_PATH.exists():
            return
        try:
            import onnxruntime as ort  # type: ignore

            self.classes = [
                line.strip()
                for line in GATE_LABELS_PATH.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            if len(self.classes) < 100:
                return
            sess = ort.InferenceSession(str(GATE_MODEL_PATH), providers=["CPUExecutionProvider"])
            self.session = sess
            self.input_name = sess.get_inputs()[0].name
        except Exception as exc:
            print(f"[WARN] Leaf gate model failed to load: {exc}")
            self.session = None

    @property
    def gate_model_loaded(self) -> bool:
        return self.session is not None and len(self.classes) >= 100

    def _preprocess_imagenet(self, img: Image.Image) -> np.ndarray:
        w, h = img.size
        short = min(w, h)
        if short > 0:
            scale = 256.0 / float(short)
            new_w = max(224, int(round(w * scale)))
            new_h = max(224, int(round(h * scale)))
            resized = img.resize((new_w, new_h), Image.Resampling.BILINEAR)
        else:
            resized = img.resize((224, 224), Image.Resampling.BILINEAR)

        left = (resized.width - 224) // 2
        top = (resized.height - 224) // 2
        cropped = resized.crop((left, top, left + 224, top + 224))
        arr = np.asarray(cropped, dtype=np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        arr = (arr - mean) / std
        arr = np.transpose(arr, (2, 0, 1))
        return np.expand_dims(arr, axis=0)

    def _pixel_signals(self, img: Image.Image) -> Dict[str, Any]:
        sample = img.copy()
        sample.thumbnail((256, 256))
        arr = np.asarray(sample, dtype=np.float32)
        h, w, _ = arr.shape
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

        total = float(h * w)
        maxc = np.maximum(np.maximum(r, g), b)
        minc = np.minimum(np.minimum(r, g), b)
        spread = maxc - minc

        # Foliage tissue: green, olive, chlorotic yellow, and necrotic brown-green
        green_mask = (g > r * 0.94) & (g > b * 1.06) & (g > 35) & (spread > 14)
        olive_mask = (g > b * 1.15) & (r > b * 1.10) & (g >= r * 0.78) & (g > 38) & (spread > 20)
        yellow_mask = (r > 125) & (g > 110) & (b < 95) & (np.abs(r - g) < 55)
        brown_mask = (r > 70) & (r < 190) & (g > 40) & (g < 140) & (b < 88) & (r > g * 1.15)
        leaf_mask = green_mask | olive_mask | yellow_mask | brown_mask

        # Center 70% crop foliage check (rejects room photos with a tiny plant in a corner)
        cy0, cy1 = int(h * 0.15), int(h * 0.85)
        cx0, cx1 = int(w * 0.15), int(w * 0.85)
        center_leaf_pct = float(np.mean(leaf_mask[cy0:cy1, cx0:cx1])) * 100.0
        center_green_pct = float(np.mean(green_mask[cy0:cy1, cx0:cx1])) * 100.0

        # Human skin tone in YCbCr space (works well across diverse skin tones)
        y_ch = 0.299 * r + 0.587 * g + 0.114 * b
        cb = 128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b
        cr = 128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b
        skin_mask = (y_ch > 55) & (cb >= 77) & (cb <= 127) & (cr >= 133) & (cr <= 173) & (r > g) & (g > b * 0.9)
        skin_pct = float(np.sum(skin_mask) / total) * 100.0
        center_skin_pct = float(np.mean(skin_mask[cy0:cy1, cx0:cx1])) * 100.0

        # White paper / blank wall / flat neutral background detection
        neutral_white_mask = (r > 180) & (g > 180) & (b > 180) & (spread < 24)
        white_pct = float(np.sum(neutral_white_mask) / total) * 100.0
        neutral_gray_mask = (spread < 18)
        neutral_pct = float(np.sum(neutral_gray_mask) / total) * 100.0

        # Sharpness / blur
        gray = y_ch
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

        return {
            "green_pct": float(np.sum(green_mask) / total) * 100.0,
            "leaf_pct": float(np.sum(leaf_mask) / total) * 100.0,
            "center_leaf_pct": center_leaf_pct,
            "center_green_pct": center_green_pct,
            "skin_pct": skin_pct,
            "center_skin_pct": center_skin_pct,
            "white_pct": white_pct,
            "neutral_pct": neutral_pct,
            "brightness": float(np.mean(gray)),
            "sharpness": sharpness,
        }

    def validate(self, image_path: Path) -> Dict[str, Any]:
        with Image.open(image_path) as raw:
            img = ImageOps.exif_transpose(raw).convert("RGB")
            px = self._pixel_signals(img)
            top5: List[Dict[str, Any]] = []
            botanical_prob = 0.0
            human_prob = 0.0
            paper_screen_prob = 0.0

            if self.gate_model_loaded:
                batch = self._preprocess_imagenet(img)
                raw_out = self.session.run(None, {self.input_name: batch})[0]
                probs = _softmax(np.asarray(raw_out[0], dtype=np.float64))
                top_idx = np.argsort(probs)[::-1][:8]
                for i in top_idx:
                    lbl = self.classes[int(i)]
                    p = float(probs[int(i)])
                    if len(top5) < 5:
                        top5.append({"label": lbl, "confidence": round(p * 100.0, 1)})
                    if _matches_any(lbl, BOTANICAL_KEYWORDS):
                        botanical_prob += p
                    if _matches_any(lbl, HUMAN_KEYWORDS):
                        human_prob += p
                    if _matches_any(lbl, PAPER_SCREEN_KEYWORDS):
                        paper_screen_prob += p

        # --- Calibrated Multi-Signal Rejection Rules ---
        # Designed to strictly reject faces, paper, blank walls, screens, and objects
        # while NEVER falsely blocking real smartphone photos of leaves (even held in hand
        # or placed on a bright table, or heavily spotted/brown diseased leaves).

        # 1) Too dark
        if px["brightness"] < 30:
            return self._reject(
                reason_code="too_dark",
                title="Image Is Too Dark — Please Scan Properly",
                message="The photo is too dark to identify any plant leaf accurately. Move to natural daylight and scan again.",
                px=px, top5=top5,
            )

        # 2) Human face / portrait / selfie (allows a hand holding a leaf if real leaf fills center)
        if (
            (human_prob >= 0.32 and px["center_leaf_pct"] < 28.0)
            or (px["center_skin_pct"] >= 34.0 and px["center_green_pct"] < 12.0 and px["center_leaf_pct"] < 24.0)
            or (px["skin_pct"] >= 42.0 and px["green_pct"] < 12.0)
        ):
            detected_hint = next((t["label"] for t in top5 if _matches_any(t["label"], HUMAN_KEYWORDS)), "human skin/face")
            return self._reject(
                reason_code="human_or_face",
                title="Not a Plant Leaf — Please Scan Properly",
                message=f"This image appears to show a human face, person, or skin ({detected_hint}), not a plant leaf. No disease or medicine is recommended.",
                px=px, top5=top5,
            )

        # 3) White paper / document / notebook / screenshot / blank surface
        # Always allow a real leaf photographed on top of a white sheet or table!
        if (
            (paper_screen_prob >= 0.28 and botanical_prob < 0.15 and px["center_leaf_pct"] < 14.0)
            or (px["white_pct"] >= 68.0 and px["center_leaf_pct"] < 14.0)
            or (px["neutral_pct"] >= 82.0 and px["center_leaf_pct"] < 12.0)
        ):
            detected_hint = next((t["label"] for t in top5 if _matches_any(t["label"], PAPER_SCREEN_KEYWORDS)), "paper/blank surface")
            return self._reject(
                reason_code="paper_or_screen",
                title="Not a Plant Leaf — Please Scan Properly",
                message=f"This image appears to show paper, text, a blank surface, or a screen ({detected_hint}), not a clear plant leaf. No disease or medicine is recommended.",
                px=px, top5=top5,
            )

        # 4) Confident non-plant object recognized by ImageNet (cup, car, dog, shoe, laptop, etc.)
        if self.gate_model_loaded and top5:
            top1_lbl = top5[0]["label"]
            top1_conf = top5[0]["confidence"] / 100.0
            if (
                top1_conf >= 0.45
                and not _matches_any(top1_lbl, BOTANICAL_KEYWORDS)
                and botanical_prob < 0.10
                and px["center_leaf_pct"] < 20.0
            ):
                return self._reject(
                    reason_code="non_plant_object",
                    title="Not a Plant Leaf — Please Scan Properly",
                    message=f"This image looks like a non-plant object ({top1_lbl}), not a plant leaf. No disease or medicine is recommended.",
                    px=px, top5=top5,
                )

        # 5) Almost zero botanical leaf tissue (allows diseased brown/yellow leaves & bright backgrounds)
        if px["leaf_pct"] < 6.0 and px["center_leaf_pct"] < 12.0:
            return self._reject(
                reason_code="not_a_leaf",
                title="No Plant Leaf Detected — Please Scan Properly",
                message="Very little green/yellow/brown plant leaf tissue was found in this photo. Place a single leaf in the center and scan again.",
                px=px, top5=top5,
            )

        # 6) Extremely blurry photo
        if px["sharpness"] < 10.0:
            return self._reject(
                reason_code="too_blurry",
                title="Photo Is Too Blurry — Please Scan Properly",
                message="The camera image is too blurry to analyze leaf spots reliably. Hold your phone steady and retake the photo.",
                px=px, top5=top5,
            )

        return {
            "is_leaf": True,
            "reason_code": "valid_leaf",
            "title": "Leaf Detected",
            "message": "Image passed non-leaf & quality checks.",
            "imagenet_top5": top5,
            "botanical_score": round(botanical_prob * 100.0, 1),
            "gate_model_loaded": self.gate_model_loaded,
            "pixel_signals": {k: round(v, 1) for k, v in px.items()},
        }

    def _reject(
        self,
        reason_code: str,
        title: str,
        message: str,
        px: Dict[str, float],
        top5: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        return {
            "is_leaf": False,
            "reason_code": reason_code,
            "title": title,
            "message": message,
            "imagenet_top5": top5,
            "gate_model_loaded": self.gate_model_loaded,
            "pixel_signals": {k: round(v, 1) for k, v in px.items()},
        }
