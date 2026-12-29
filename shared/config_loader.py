import json
from pathlib import Path
import streamlit as st

# Go up one level from shared/ to the repo root
APP_DIR = Path(__file__).parent.parent
CONFIG_DIR = APP_DIR / "config"


def load_country_configs():
    """Load all country config files."""
    configs = {}
    search_dirs = [CONFIG_DIR, APP_DIR] if CONFIG_DIR.is_dir() else [APP_DIR]
    for folder in search_dirs:
        for f in sorted(folder.glob("*.json")):
            try:
                cfg = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                st.error(f"Failed to read {f.name}: {e}")
                continue
            if isinstance(cfg, dict) and "key" in cfg and "asset_path" in cfg:
                configs.setdefault(cfg["key"], cfg)
        if configs:
            break
    return configs


def country_label(cfg):
    name = cfg["name_ar"] if st.session_state.get("lang") == "ar" else cfg["name_en"]
    return f"{cfg.get('flag', '')} {name}".strip()
