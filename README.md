# Nano AI Plant Assistant

**AI-Powered Plant Health Detection and Management**  
*SNS College of Technology (SNS Institutions)*

**Project Team:**
- **PRAVEEN BALAJI B** (`713526AM071`)
- **PRAVIN VIJAY P** (`713526AM073`)
- **AKASH M** (`713526AM006`)

---

## Architecture (Two Data Paths → One Unified Assessment)

1. **Image Path:** `Leaf Image → AI Analysis → Health Assessment → Suggestions`
2. **Nano Path:** `Nano-enabled Sensor Data → AI-assisted Stress Assessment`

---

## Folder Structure

```text
NANO AI PLANT WEB PROJECT/
├── backend/
│   ├── app.py                   # FastAPI server (REST API + serves frontend/)
│   ├── database.py              # SQLite persistence (users, sessions, scans, plants, diseases, treatments, sensors)
│   ├── knowledge_base.py        # Evidence-based plant, disease, treatment & regional reference data
│   ├── model_loader.py          # Real TensorFlow/Keras loader + image quality diagnostics
│   ├── train_model.py           # MobileNetV2 transfer-learning training script
│   ├── class_labels.json        # Standard PlantVillage 38-class template
│   ├── requirements.txt         # Core Python dependencies
│   ├── MODEL_SETUP_GUIDE.md     # Dataset download & model training instructions
│   ├── models/                  # Drop trained plant_disease_model.keras + class_labels.json here
│   └── uploads/                 # Stored leaf scan images
├── frontend/
│   ├── index.html               # Complete responsive glassmorphism web app
│   ├── css/styles.css           # Design system + printable report styles
│   ├── js/
│   │   ├── api.js               # Backend REST client
│   │   ├── charts.js            # Offline-ready Canvas telemetry charts
│   │   ├── map.js               # Leaflet disease reference map + voluntary geolocation weather
│   │   └── app.js               # SPA router, scanner, camera, library, history, medicines, sensors, auth
│   └── assets/
│       └── hero-reference.jpg   # Uploaded farmer-and-drone reference image
├── start_windows.bat            # Quick Windows launcher
└── README.md
```

---

## Exact Installation & Run Commands (Windows PowerShell)

### 1. Open terminal in `backend/`
```powershell
cd "c:\Users\LENOVO\Downloads\NANO AI PLANT WEB PROJECT\backend"
```

### 2. Install core dependencies (using signed Microsoft Store Python 3.13)
```powershell
py -3.13 -m pip install --user -r requirements.txt
```

### 3. Start the server (uses port 8080 to avoid conflicts)
```powershell
py -3.13 -m uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```

Or double-click `start_windows.bat` in the project root!

### 4. Open in your browser
- **Web App:** http://127.0.0.1:8080
- **API Docs (Swagger):** http://127.0.0.1:8080/docs
- **Health Check:** http://127.0.0.1:8080/health

---

## Honest AI Model Note

No trained `.keras` / `.h5` model file was present in the project folder when this application was created.  
Because of our strict AI honesty standards:
- **Zero fake disease predictions or random confidence values are generated.**
- While no model file is present, `/predict` computes genuine **Pillow/NumPy image quality diagnostics** (resolution, brightness, sharpness/blur, green/yellow/brown tissue ratio), saves records to SQLite history, and clearly indicates `Model Not Loaded`.
- Follow [backend/MODEL_SETUP_GUIDE.md](backend/MODEL_SETUP_GUIDE.md) to train and activate a real **MobileNetV2 PlantVillage classifier** (`backend/models/plant_disease_model.keras` + `class_labels.json`).

---

## Key Features
- Zero-question farmer workflow (just upload or capture a leaf photo)
- Animated glassmorphism scanner with upload progress bar & device camera modal
- Full **A–G Diagnosis Report** + **Printable Report** (`window.print()`)
- Persistent **SQLite Plant History** (search, filter, view, print, delete)
- Searchable **Plant Library** (12 crops & medicinal plants including Tulsi — Today's Plant Insight)
- **Basic Medicines** (Biological, Organic, Cultural, Conventional Reference — no invented dosages)
- **Disease Prevention Playbook** (Water, Soil, Spacing, Sanitation, Genetics, Scouting)
- Interactive **Leaflet Geographical Disease Reference Map** with voluntary geolocation & live Open-Meteo weather risk
- **Nano-Enabled Sensor Monitor** with offline Canvas line charts, stress score engine, demo-data transparency, and live `POST /api/sensors` REST endpoint
- Complete **About** page preserving all PPT content, architecture diagram, and all 3 team members
