# Model Setup & Training Guide — Nano AI Plant Assistant

Nano AI Plant Assistant follows strict AI honesty rules: **no fake predictions, no random diseases, no fabricated confidence scores.**

When the project is freshly cloned without a trained model file in `backend/models/`, the backend detects this and clearly reports `model_loaded: false`. Follow these steps to train and activate a real plant disease classification model.

---

## 1. Recommended Dataset (PlantVillage)

The standard open-source benchmark for leaf disease classification is the **PlantVillage** dataset (54,000+ labeled leaf images across 14 crop species and 38 healthy/diseased classes):

- Kaggle mirror: *New Plant Diseases Dataset (Augmented)* or *PlantVillage Dataset*
- Organize the extracted folders by class name:

```text
dataset/
├── train/
│   ├── Apple___Apple_scab/
│   ├── Apple___healthy/
│   ├── Tomato___Early_blight/
│   ├── Tomato___Late_blight/
│   └── ...
└── val/
    ├── Apple___Apple_scab/
    ├── Apple___healthy/
    └── ...
```

*(If you only have a single folder of class subdirectories, pass `--split 0.2` to `train_model.py` and it splits automatically.)*

---

## 2. Install TensorFlow Training Dependencies

Inside your Python virtual environment:

```bash
pip install tensorflow==2.18.0 scikit-learn==1.6.0 matplotlib==3.9.3
```

---

## 3. Train with Transfer Learning (MobileNetV2)

Run from the `backend/` folder:

```bash
python train_model.py --data_dir "path/to/dataset/train" --val_dir "path/to/dataset/val" --epochs 15 --fine_tune_epochs 5 --batch_size 32
```

Or with a single folder auto-split:

```bash
python train_model.py --data_dir "path/to/plantvillage_color" --split 0.2 --epochs 15 --fine_tune_epochs 5
```

What `train_model.py` produces automatically:
- `models/plant_disease_model.keras` — trained model ready for inference
- `models/class_labels.json` — exact class order, input dimensions, and preprocessing spec
- `models/training_history.png` — accuracy & loss curves for your college exhibition presentation
- `models/evaluation_metrics.json` — validation accuracy, top-3 accuracy, and macro F1 score (use **these real numbers**, never invented percentages!)

---

## 4. Restart the Backend

```bash
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

Verify with `GET http://127.0.0.1:8000/health`:
- `"model_loaded": true`
- `"num_classes": 38` (or your dataset's count)
- `"preprocessing": "mobilenet_v2"`

The frontend header badge automatically switches to **AI System Online · Model Ready**, and `/predict` performs genuine neural-network inference with confidence thresholding (`>= 0.65`) and unknown-image rejection.

---

## 5. Field-Readiness Note (Important for Exhibition Judges)

PlantVillage images are mostly photographed against clean lab backgrounds. Real field photos with complex soil/sky backgrounds can reduce accuracy. Mentioning this honestly — along with top-3 probabilities, low-confidence rejection, and plans for PlantDoc/field-captured fine-tuning — demonstrates strong ML engineering maturity.
