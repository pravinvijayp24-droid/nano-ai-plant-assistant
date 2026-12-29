"""
Nano AI Plant Assistant — SQLite Database Layer
Persists users, scan history, plants, diseases, treatments, and sensor readings.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from knowledge_base import DEMO_SENSOR_HISTORY, DISEASE_KNOWLEDGE, MEDICINES_DATA, PLANTS_DATA

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("DATA_DIR", str(BASE_DIR)))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "nano_plant_ai.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, _ = stored_hash.split("$", 1)
    except ValueError:
        return False
    return secrets.compare_digest(hash_password(password, salt), stored_hash)


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'farmer',
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            image_filename TEXT NOT NULL,
            image_url TEXT NOT NULL,
            plant_name TEXT NOT NULL,
            disease_name TEXT NOT NULL,
            classification TEXT NOT NULL,
            confidence REAL,
            model_loaded INTEGER NOT NULL DEFAULT 0,
            raw_label TEXT,
            report_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            id TEXT PRIMARY KEY,
            common_name TEXT NOT NULL,
            scientific_name TEXT NOT NULL,
            category TEXT NOT NULL,
            featured INTEGER DEFAULT 0,
            data_json TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS diseases (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            data_json TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS treatments (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            data_json TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            node_id TEXT NOT NULL,
            soil_moisture REAL NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            soil_ph REAL NOT NULL,
            light_lux REAL DEFAULT 0,
            is_demo INTEGER NOT NULL DEFAULT 0,
            recorded_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            detail TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Seed plants
    for p in PLANTS_DATA:
        cur.execute(
            "INSERT OR REPLACE INTO plants (id, common_name, scientific_name, category, featured, data_json) VALUES (?, ?, ?, ?, ?, ?)",
            (p["id"], p["common_name"], p["scientific_name"], p["category"], 1 if p.get("featured") else 0, json.dumps(p)),
        )

    # Seed diseases
    for key, profile in DISEASE_KNOWLEDGE.items():
        cur.execute(
            "INSERT OR REPLACE INTO diseases (id, name, data_json) VALUES (?, ?, ?)",
            (key.replace(" ", "_"), key.title(), json.dumps(profile)),
        )

    # Seed treatments
    for m in MEDICINES_DATA:
        cur.execute(
            "INSERT OR REPLACE INTO treatments (id, name, category, data_json) VALUES (?, ?, ?, ?)",
            (m["id"], m["name"], m["category"], json.dumps(m)),
        )

    # Seed demo sensor history ONLY if table is empty
    cur.execute("SELECT COUNT(*) FROM sensor_readings")
    if cur.fetchone()[0] == 0:
        for row in DEMO_SENSOR_HISTORY:
            cur.execute(
                """INSERT INTO sensor_readings
                   (node_id, soil_moisture, temperature, humidity, soil_ph, light_lux, is_demo, recorded_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    row["node_id"],
                    row["soil_moisture"],
                    row["temperature"],
                    row["humidity"],
                    row["soil_ph"],
                    row["light_lux"],
                    row["is_demo"],
                    row["recorded_at"],
                ),
            )

    conn.commit()
    conn.close()


def log_activity(action: str, detail: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO activity_log (action, detail, created_at) VALUES (?, ?, ?)",
        (action, detail, datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()
    conn.close()


def save_scan(
    image_filename: str,
    image_url: str,
    plant_name: str,
    disease_name: str,
    classification: str,
    confidence: Optional[float],
    model_loaded: bool,
    raw_label: Optional[str],
    report: Dict[str, Any],
    user_id: Optional[int] = None,
) -> Dict[str, Any]:
    created_at = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO scans
           (user_id, image_filename, image_url, plant_name, disease_name, classification,
            confidence, model_loaded, raw_label, report_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            image_filename,
            image_url,
            plant_name,
            disease_name,
            classification,
            confidence,
            1 if model_loaded else 0,
            raw_label,
            json.dumps(report),
            created_at,
        ),
    )
    scan_id = cur.lastrowid
    conn.commit()
    conn.close()
    log_activity(
        "Leaf scan",
        f"{plant_name} — {disease_name}" if model_loaded else f"Image checked ({classification})",
    )
    return {
        "id": scan_id,
        "image_filename": image_filename,
        "image_url": image_url,
        "plant_name": plant_name,
        "disease_name": disease_name,
        "classification": classification,
        "confidence": confidence,
        "model_loaded": model_loaded,
        "raw_label": raw_label,
        "report": report,
        "created_at": created_at,
    }


def list_scans(search: str = "", filter_status: str = "all") -> List[Dict[str, Any]]:
    conn = get_connection()
    clauses: List[str] = []
    params: List[Any] = []

    if search.strip():
        like = f"%{search.strip()}%"
        clauses.append("(plant_name LIKE ? OR disease_name LIKE ? OR classification LIKE ?)")
        params.extend([like, like, like])

    if filter_status and filter_status.lower() != "all":
        clauses.append("LOWER(classification) = ?")
        params.append(filter_status.lower())

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"SELECT * FROM scans {where_sql} ORDER BY id DESC",
        params,
    ).fetchall()
    conn.close()

    results = []
    for r in rows:
        results.append({
            "id": r["id"],
            "image_filename": r["image_filename"],
            "image_url": r["image_url"],
            "plant_name": r["plant_name"],
            "disease_name": r["disease_name"],
            "classification": r["classification"],
            "confidence": r["confidence"],
            "model_loaded": bool(r["model_loaded"]),
            "raw_label": r["raw_label"],
            "report": json.loads(r["report_json"]),
            "created_at": r["created_at"],
        })
    return results


def get_scan(scan_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    r = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
    conn.close()
    if not r:
        return None
    return {
        "id": r["id"],
        "image_filename": r["image_filename"],
        "image_url": r["image_url"],
        "plant_name": r["plant_name"],
        "disease_name": r["disease_name"],
        "classification": r["classification"],
        "confidence": r["confidence"],
        "model_loaded": bool(r["model_loaded"]),
        "raw_label": r["raw_label"],
        "report": json.loads(r["report_json"]),
        "created_at": r["created_at"],
    }


def delete_scan(scan_id: int) -> Optional[str]:
    conn = get_connection()
    row = conn.execute("SELECT image_filename FROM scans WHERE id = ?", (scan_id,)).fetchone()
    if not row:
        conn.close()
        return None
    filename = row["image_filename"]
    conn.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()
    return filename


def get_plants(search: str = "", category: str = "All") -> List[Dict[str, Any]]:
    conn = get_connection()
    clauses = []
    params: List[Any] = []
    if category and category != "All":
        clauses.append("category = ?")
        params.append(category)
    if search.strip():
        like = f"%{search.strip()}%"
        clauses.append("(common_name LIKE ? OR scientific_name LIKE ? OR data_json LIKE ?)")
        params.extend([like, like, like])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(f"SELECT data_json FROM plants {where} ORDER BY featured DESC, common_name ASC", params).fetchall()
    conn.close()
    return [json.loads(r["data_json"]) for r in rows]


def get_treatments(category: str = "All", search: str = "") -> List[Dict[str, Any]]:
    conn = get_connection()
    clauses = []
    params: List[Any] = []
    if category and category != "All":
        clauses.append("category = ?")
        params.append(category)
    if search.strip():
        like = f"%{search.strip()}%"
        clauses.append("(name LIKE ? OR data_json LIKE ?)")
        params.extend([like, like])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(f"SELECT data_json FROM treatments {where} ORDER BY category ASC, name ASC", params).fetchall()
    conn.close()
    return [json.loads(r["data_json"]) for r in rows]


def list_sensor_readings(limit: int = 24) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM sensor_readings ORDER BY id ASC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_sensor_reading(node_id: str, soil_moisture: float, temperature: float, humidity: float, soil_ph: float, light_lux: float = 0.0, is_demo: bool = False) -> Dict[str, Any]:
    now_label = datetime.now().strftime("%H:%M")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO sensor_readings
           (node_id, soil_moisture, temperature, humidity, soil_ph, light_lux, is_demo, recorded_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (node_id, soil_moisture, temperature, humidity, soil_ph, light_lux, 1 if is_demo else 0, now_label),
    )
    row_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {
        "id": row_id,
        "node_id": node_id,
        "soil_moisture": soil_moisture,
        "temperature": temperature,
        "humidity": humidity,
        "soil_ph": soil_ph,
        "light_lux": light_lux,
        "is_demo": 1 if is_demo else 0,
        "recorded_at": now_label,
    }


def get_stats(supported_classes: int) -> Dict[str, Any]:
    conn = get_connection()
    total_scans = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    successful = conn.execute("SELECT COUNT(*) FROM scans WHERE model_loaded = 1 AND classification IN ('Healthy', 'Diseased')").fetchone()[0]
    healthy = conn.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Healthy'").fetchone()[0]
    diseased = conn.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Diseased'").fetchone()[0]
    uncertain = conn.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Uncertain'").fetchone()[0]
    pending_model = conn.execute("SELECT COUNT(*) FROM scans WHERE model_loaded = 0").fetchone()[0]
    plant_count = conn.execute("SELECT COUNT(*) FROM plants").fetchone()[0]
    activities = [dict(r) for r in conn.execute("SELECT action, detail, created_at FROM activity_log ORDER BY id DESC LIMIT 6").fetchall()]
    conn.close()
    return {
        "total_scans": total_scans,
        "successful_predictions": successful,
        "healthy_count": healthy,
        "diseased_count": diseased,
        "uncertain_count": uncertain,
        "pending_model_checks": pending_model,
        "plant_library_count": plant_count,
        "supported_model_classes": supported_classes,
        "recent_activity": activities,
    }


def create_user(name: str, email: str, password: str) -> Dict[str, Any]:
    email_clean = email.strip().lower()
    conn = get_connection()
    existing = conn.execute("SELECT id FROM users WHERE email = ?", (email_clean,)).fetchone()
    if existing:
        conn.close()
        raise ValueError("An account with this email already exists.")
    created = datetime.now().isoformat(timespec="seconds")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (name.strip(), email_clean, hash_password(password), "farmer", created),
    )
    user_id = cur.lastrowid
    token = secrets.token_urlsafe(32)
    cur.execute("INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)", (token, user_id, created))
    conn.commit()
    conn.close()
    return {"token": token, "user": {"id": user_id, "name": name.strip(), "email": email_clean, "role": "farmer"}}


def login_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    email_clean = email.strip().lower()
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email_clean,)).fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        conn.close()
        return None
    token = secrets.token_urlsafe(32)
    conn.execute("INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)", (token, row["id"], datetime.now().isoformat(timespec="seconds")))
    conn.commit()
    conn.close()
    return {"token": token, "user": {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}}


def get_session_user(token: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute(
        "SELECT u.id, u.name, u.email, u.role FROM sessions s JOIN users u ON s.user_id = u.id WHERE s.token = ?",
        (token,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_session(token: str) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


def reset_user_password(email: str, new_password: str) -> Dict[str, Any]:
    """Reset (or create if new) a website-only Nano AI password securely hashed with PBKDF2."""
    email_clean = email.strip().lower()
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    row = conn.execute("SELECT id, name, email, role FROM users WHERE email = ?", (email_clean,)).fetchone()
    if not row:
        # Auto-create website-only account cleanly if the email wasn't registered yet
        auto_name = email_clean.split("@")[0].replace(".", " ").title() or "Farmer"
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (auto_name, email_clean, hash_password(new_password), "farmer", now),
        )
        user_id = cur.lastrowid
        user_info = {"id": user_id, "name": auto_name, "email": email_clean, "role": "farmer"}
    else:
        user_id = row["id"]
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user_id),
        )
        # Invalidate old sessions after password reset
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        user_info = {"id": user_id, "name": row["name"], "email": row["email"], "role": row["role"]}

    token = secrets.token_urlsafe(32)
    conn.execute("INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)", (token, user_id, now))
    conn.commit()
    conn.close()
    return {"token": token, "user": user_info}
