# Trained AI Model Directory

Place your trained TensorFlow/Keras plant disease classification model in this folder so the backend automatically enables real AI inference:

- `plant_disease_model.keras` (recommended) **or** `plant_disease_model.h5`
- `class_labels.json` (generated automatically alongside the model by `../train_model.py` — MUST match the exact output neuron index order of your trained model)

Until a valid trained model file is placed here, the **Nano AI Plant Assistant** backend operates in honest **Model Unavailable** mode:
- `/health` reports `"model_loaded": false`.
- `/predict` never invents fake disease names or confidence percentages; it returns real uploaded-image quality metrics (resolution, brightness, blur estimate, green pixel ratio) and instructs the user how to load a trained model.

See `../MODEL_SETUP_GUIDE.md` for full dataset download and training instructions.
