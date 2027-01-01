"""
Agricultural Groundwater Analysis Dashboard
============================================
A single, configurable Streamlit app serving all country deployments
(Jordan, Iraq, Palestine, ...). Country settings live in config/*.json —
to add a new country you only add a config file and the GEE assets.

Data: monthly abstraction (mm, m3) and recharge images stored as
Google Earth Engine assets named  <parameter>_<YYYY>_<MM>.

Authentication: a GEE service-account key stored in Streamlit secrets
under [gee_credentials]  (see docs/03_deploy_streamlit_EN.md).
"""

import json
import traceback
from datetime import datetime
from pathlib import Path

import ee
import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from folium.plugins import Fullscreen, MousePosition, Draw
from streamlit_folium import st_folium
import base64
import pyproj
import mgrs
import uuid
from shared.translations import TRANSLATIONS, t
from shared.css import css_content
from shared.config_loader import APP_DIR, CONFIG_DIR, load_country_configs, country_label
from shared.ee_setup import initialize_ee, get_ee_assets, parse_asset_date
from shared.map_helpers import (
    create_base_map, add_ee_layer, PALETTES, UNITS,
    get_image_min_max, get_vis_params,
    selection_to_ee_geometry, add_colormap,
    _collection_with_dates, _time_series_for_geometry,
    get_regional_summary, get_time_series_data,
)
from shared.charts import (
    create_empty_time_series_plot,
    create_time_series_plot,
    to_csv_bytes,
    create_regional_summary_plot,
)
from shared.footer import render_related_resources, render_footer
from pages.groundwater import render as render_groundwater_page
from pages.surface_water import render as render_surface_water_page
from pages.dams import render as render_dams_page



def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        return ""


# ==================== Main app ====================
def main():
    if "lang" not in st.session_state:
        st.session_state.lang = "en"

    if "selected_parameter" not in st.session_state:
        st.session_state.selected_parameter = "abstraction_mm"

    if "selected_date_str" not in st.session_state:
        st.session_state.selected_date_str = None

    if "date_range" not in st.session_state:
        st.session_state.date_range = None

    if "search_lat" not in st.session_state:
        st.session_state.search_lat = None

    if "search_lng" not in st.session_state:
        st.session_state.search_lng = None

    if "search_pending" not in st.session_state:
        st.session_state.search_pending = False
        
    if "show_location_form" not in st.session_state:
        st.session_state.show_location_form = False

    # --- ADD THESE THREE LINES HERE ---
    if "sel_abs" not in st.session_state:
        st.session_state.sel_abs = "abstraction_mm"
    if "sel_rc" not in st.session_state:
        st.session_state.sel_rc = "Off"
    if "sel_ana" not in st.session_state:
        st.session_state.sel_ana = "Off"
    # ----------------------------------

    st.set_page_config(
        page_title=t("page_title"),
        page_icon="💧",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # ---- Initialize current page in session state ----
    if "current_page" not in st.session_state:
        st.session_state.current_page = "groundwater"

    # ---- Tab bar (above the banner) ----
    tab_col1, tab_col2, tab_col3 = st.columns([1, 1, 1])

    with tab_col1:
        if st.button(
            t("tab_groundwater"),
            key="tab_gw_btn",
            use_container_width=True,
            type="primary" if st.session_state.current_page == "groundwater" else "secondary"
        ):
            st.session_state.current_page = "groundwater"
            st.rerun()

    with tab_col2:
        if st.button(
            t("tab_surface_water"),
            key="tab_sw_btn",
            use_container_width=True,
            type="primary" if st.session_state.current_page == "surface_water" else "secondary"
        ):
            st.session_state.current_page = "surface_water"
            st.rerun()

    with tab_col3:
        if st.button(
            t("tab_dams"),
            key="tab_dams_btn",
            use_container_width=True,
            type="primary" if st.session_state.current_page == "dams" else "secondary"
        ):
            st.session_state.current_page = "dams"
            st.rerun()

    # ============================================================
    # ✅ FIX: Initialize Earth Engine FIRST — before any widget that
    # calls get_ee_assets(). Previously this was further down inside
    # main(), which caused:
    #   "Error in get_ee_assets: Earth Engine client library not initialized"
    # ============================================================
    try:
        if not initialize_ee():
            st.error(t("ee_init_failed"))
            st.stop()
    except Exception as e:
        st.error(f"{t('ee_init_critical')}: {str(e)}")
        st.error(traceback.format_exc())
        st.stop()

    
    st.markdown(css_content, unsafe_allow_html=True)

    # ---- TOP BAR: language + country ----
    configs = load_country_configs()

    if not configs:
        st.error(
            "No country configuration was found.\n\n"
            "The app expects at least one country JSON file (with a `key` and an "
            "`asset_path`) inside a **`config/`** folder next to `streamlit_app.py`.\n\n"
            "On GitHub: open your config file, click the ✏️ edit pencil, and rename it "
            "to `config/yourcountry.json` (typing `config/` before the name creates the "
            "folder). Then commit — the app will redeploy automatically."
        )
        st.stop()

    country_keys = list(configs.keys())
    if len(country_keys) == 1:
        selected_country = country_keys[0]
    else:
        try:
            default_key = st.query_params.get("country", country_keys[0])
        except AttributeError:
            default_key = st.experimental_get_query_params().get("country", [country_keys[0]])[0]
        if default_key not in configs:
            default_key = country_keys[0]
        selected_country = st.selectbox(
            t("country"),
            options=country_keys,
            index=country_keys.index(default_key),
            format_func=lambda k: country_label(configs[k]),
            label_visibility="collapsed",
        )
    cfg = configs[selected_country]

    # ---- RTL support ----
    dir_attr = "rtl" if st.session_state.lang in ["ar", "ku"] else "ltr"

    # ---- COSMIC BLOOM BANNER - Full Width with Title Left ----

    # Load logos for the banner
    logo1_b64 = get_base64_image("logo1.png")
    logo2_b64 = get_base64_image("logo2.png")
    region_b64 = get_base64_image("region_icon.png")
    
    logo1_html = f'<img src="data:image/png;base64,{logo1_b64}" style="height: 150px; margin-right: 20px;" alt="Logo 1">' if logo1_b64 else ""
    logo2_html = f'<img src="data:image/png;base64,{logo2_b64}" style="height: 150px; margin-left: 20px;" alt="Logo 2">' if logo2_b64 else ""

    banner_html = (
        '<div class="banner">'
        '<div class="banner-inner">'
        '<div style="display: flex; gap: 0px;">'
        + logo1_html + logo2_html +
        '</div>'
        '<div class="banner-title">'
        '<h1>&#128167; ' + t('dashboard_header') + '</h1>'
        '<div class="subtitle">' + cfg.get('name_en', '') + ' | ' + datetime.now().strftime('%Y') + '</div>'
        '<div class="welcome">' + t('welcome_subtitle') + '</div>'
        '</div>'
        '</div>'
        '</div>'
        )

    st.markdown(banner_html, unsafe_allow_html=True)
    
    # Create a flex container for the top-right buttons
    st.markdown('<div class="top-right-container">', unsafe_allow_html=True)
    
    # Use columns for layout, but force them onto one line with CSS
    c1, c2, c3, c4, c5, c6 = st.columns([3.2, 0.8, 0.7, 0.7, 0.7, 0.7])
    
    # Info Button (Opens Guide Directly)
    with c3:
        # Changed to BLOB instead of RAW, and removed the .pdf extension
        pdf_url = "https://github.com/Amer-2026/Groundwater-Analysis-Dashboard-ERBIL/blob/main/Dashboard%20Guide.pdf"
        
        st.link_button(t("info_btn"), pdf_url, use_container_width=True)
        # Use the saved session state to determine whether to show the button
        active_info = st.session_state.get("info_selection")
        
        if active_info == "📄 Indicators Guide":
            pdf_url = "https://raw.githubusercontent.com/Amer-2026/Groundwater-Analysis-Dashboard-ERBIL/main/Indicators%20Guide%20.pdf"
            
            st.link_button(
                "📥 Open Guide (PDF)", 
                pdf_url, 
                use_container_width=True
            )
            
    # Reset Button (c4)
    with c4:
        if st.button(t("btn_reset"), key="reset_btn", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # NEW Download Button (Copied from Abstraction)
    with c5:
        dl_options = ["download_data", "download_report"]
        dl_labels = [t("download_data"), t("download_report")]
        
        selected_dl_label = st.selectbox(
            "Download",
            options=dl_labels,
            index=0,  # <--- Default to first option ("Download Data")
            key="download_selector",
            label_visibility="collapsed"
        )
            
    # Language Selector (c6)
    with c6:
        lang_options = {"English": "en", "العربية": "ar", "کوردی": "ku"}
        current_lang_label = [k for k, v in lang_options.items() if v == st.session_state.lang][0]
        
        with st.container(key="lang_wrap"):
            selected_label = st.selectbox(
                "Language",
                options=list(lang_options.keys()),
                index=list(lang_options.keys()).index(current_lang_label),
                key="lang_selector_banner",
                label_visibility="collapsed",
            )
            
        if selected_label is not None and lang_options[selected_label] != st.session_state.lang:
            st.session_state.lang = lang_options[selected_label]
            # Reset the map layer selector so it picks up the new language
            if "map_layer_selector" in st.session_state:
                del st.session_state["map_layer_selector"]
            st.rerun()
            
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ---- Page router ----
    if st.session_state.current_page == "groundwater":
        try:
            _assets = get_ee_assets(cfg["asset_path"])
        except Exception:
            _assets = []
        render_groundwater_page(cfg, _assets)
    elif st.session_state.current_page == "surface_water":
        try:
            _assets = get_ee_assets(cfg["asset_path"])
        except Exception:
            _assets = []
        render_surface_water_page(cfg, _assets)
    elif st.session_state.current_page == "dams":
        try:
            _assets = get_ee_assets(cfg["asset_path"])
        except Exception:
            _assets = []
        render_dams_page(cfg, _assets)


    # ---- Related Resources & Footer ----
    render_related_resources()
    render_footer()


if __name__ == "__main__":
    main()
