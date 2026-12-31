import ee
import pandas as pd
import streamlit as st
from datetime import datetime

from shared.translations import t
from shared.ee_setup import get_ee_assets, parse_asset_date
from shared.map_helpers import (
    create_base_map, add_ee_layer, get_vis_params,
    selection_to_ee_geometry, add_colormap,
    _collection_with_dates, _time_series_for_geometry, get_regional_summary,
)
from shared.charts import (
    create_empty_time_series_plot, create_time_series_plot,
    to_csv_bytes, create_regional_summary_plot,
)


def render(cfg, assets, selected_date_str=None):
    """Render the Groundwater page content (controls, map, stats, charts)."""

    # ---- Navigation Buttons row ----
    st.markdown("---")
    nav_col1, nav_col2, nav_col3, nav_col_month, nav_col_range, nav_col6, nav_col7 = st.columns(
        [1, 1, 1, 1, 1.2, 1.2, 1.1]
    )

    if "selected_location" not in st.session_state:
        st.session_state.selected_location = "subnational"

    # --- Column 1: Region Dropdown ---
    with nav_col1:
        loc_labels = [
            f"▼ {t('nav_subnational')}",
            f"    {t('city_erbil')}",
            f"▼ {t('nav_national')}",
            f"    {t('city_duhok')}",
            f"    {t('city_hawler')}",
            f"    {t('city_sulaimaniy')}",
            f"    {t('city_halabja')}",
        ]
        mapping_loc = {
            f"▼ {t('nav_subnational')}": "subnational_header",
            f"    {t('city_erbil')}": "erbil_shamamk",
            f"▼ {t('nav_national')}": "national_header",
            f"    {t('city_duhok')}": "duhok",
            f"    {t('city_hawler')}": "hawler",
            f"    {t('city_sulaimaniy')}": "sulaimaniy",
            f"    {t('city_halabja')}": "halabja",
        }
        current_loc_map = {
            "erbil_shamamk": f"    {t('city_erbil')}",
            "duhok": f"    {t('city_duhok')}",
            "hawler": f"    {t('city_hawler')}",
            "sulaimaniy": f"    {t('city_sulaimaniy')}",
            "halabja": f"    {t('city_halabja')}",
        }
        current_loc_label = current_loc_map.get(
            st.session_state.selected_location, f"    {t('city_erbil')}"
        )
        current_idx = loc_labels.index(current_loc_label) if current_loc_label in loc_labels else 1

        selected_label = st.selectbox(
            "Region", options=loc_labels, index=current_idx,
            key="region_selector", label_visibility="collapsed",
        )
        if selected_label is not None and selected_label not in [
            f"▼ {t('nav_subnational')}", f"▼ {t('nav_national')}"
        ]:
            new_location = mapping_loc.get(selected_label, "erbil_shamamk")
            if new_location != st.session_state.selected_location:
                st.session_state.selected_location = new_location
                st.rerun()

    # --- Column 2: Abstraction Dropdown ---
    with nav_col2:
        abs_options = ["Off", "abstraction_mm", "abstraction_m3"]
        abs_labels = [
            f"🔴 {t('nav_abstraction_mm')} (Off)",
            f"🟢 {t('nav_abstraction_mm')}",
            f"🟢 {t('nav_abstraction_m3')}",
        ]
        current_abs = st.session_state.get("sel_abs", "abstraction_mm")
        current_abs_idx = abs_options.index(current_abs) if current_abs in abs_options else 1

        selected_abs_label = st.selectbox(
            "Abstraction", options=abs_labels, index=current_abs_idx,
            key="abs_selector", label_visibility="collapsed",
        )
        new_abs = abs_options[abs_labels.index(selected_abs_label)]
        if new_abs != current_abs:
            st.session_state.sel_abs = new_abs
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 3: Recharge Dropdown ---
    with nav_col3:
        rc_options = ["Off", "recharge_mm", "recharge_m3"]
        rc_labels = [
            f"🔴 {t('nav_recharge_mm')} (Off)",
            f"🟢 {t('nav_recharge_mm')}",
            f"🟢 {t('nav_recharge_m3')}",
        ]
        current_rc = st.session_state.get("sel_rc", "Off")
        current_rc_idx = rc_options.index(current_rc) if current_rc in rc_options else 0

        selected_rc_label = st.selectbox(
            "Recharge", options=rc_labels, index=current_rc_idx,
            key="rc_selector", label_visibility="collapsed",
        )
        new_rc = rc_options[rc_labels.index(selected_rc_label)]
        if new_rc != current_rc:
            st.session_state.sel_rc = new_rc
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 4: Analysis Dropdown ---
    with nav_col_month:
        ana_options = ["Off", "wsi", "water_balance", "irrigation", "climate_header", "aeti", "pet", "precip", "pwl"]
        ana_labels = [
            f"🔴 {t('nav_analysis')} (Off)",
            f"🟢 {t('nav_wsi')}",
            f"🟢 {t('nav_water_balance')}",
            f"🟢 {t('nav_irrigation')}",
            f"▼ {t('nav_climate_et')}",
            f"    🟢 {t('nav_aeti')}",
            f"    🟢 {t('nav_pet')}",
            f"    🟢 {t('nav_precip')}",
            f"    🟢 {t('nav_pwl')}",
        ]
        current_ana = st.session_state.get("sel_ana", "Off")
        current_ana_idx = ana_options.index(current_ana) if current_ana in ana_options else 0

        selected_ana_label = st.selectbox(
            "Analysis", options=ana_labels, index=current_ana_idx,
            key="analysis_selector", label_visibility="collapsed",
        )
        selected_idx = ana_labels.index(selected_ana_label)
        new_ana = ana_options[selected_idx]
        if new_ana != "climate_header" and new_ana != current_ana:
            st.session_state.sel_ana = new_ana
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- START DATE & END DATE ---
    try:
        asset_path = cfg["asset_path"]
        assets_list = get_ee_assets(asset_path)
        if assets_list:
            asset_dates = [d for d in (parse_asset_date(a) for a in assets_list) if d is not None]
            if asset_dates:
                min_date, max_date = min(asset_dates), max(asset_dates)
                if st.session_state.date_range is None:
                    st.session_state.date_range = (min_date.date(), max_date.date())
    except Exception as e:
        st.warning(f"Could not load dates: {e}")

    with nav_col_range:
        if st.button("📅 Start date", key="btn_start_cal_top", use_container_width=True):
            st.session_state.active_cal = "start"
            st.rerun()

    with nav_col6:
        if st.button("📅 End date", key="btn_end_cal_top", use_container_width=True):
            st.session_state.active_cal = "end"
            st.rerun()

    # --- INLINE TARGET DATE FORM ---
    if st.session_state.get("active_cal"):
        active = st.session_state.get("active_cal")
        col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 1, 1, 1, 1.2, 1.2, 1.1])
        form_col = col5 if active == "start" else col6

        with form_col:
            with st.container(key="date_form_wrap"):
                st.markdown(f"### {active.upper()} DATE", unsafe_allow_html=True)
                st.write(f"Current date: **{st.session_state.date_range[0].strftime('%Y / %m / %d') if active == 'start' else st.session_state.date_range[1].strftime('%Y / %m / %d')}**")

                cal_years = [str(y) for y in range(2018, 2031)]
                current_year = st.session_state.date_range[0].year if active == 'start' else st.session_state.date_range[1].year
                sel_year = st.selectbox("Year", cal_years, index=cal_years.index(str(current_year)), key="cal_year_form")

                cal_months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                sel_month = st.selectbox("Month", cal_months, index=0, key="cal_month_form")

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("❌ Cancel", key="cancel_date_form", use_container_width=True):
                        st.session_state.active_cal = None
                        st.rerun()
                with c2:
                    if st.button("✔ Select", key="submit_date_form", type="primary", use_container_width=True):
                        new_date = datetime(int(sel_year), cal_months.index(sel_month) + 1, 1).date()
                        if active == "start":
                            st.session_state.date_range = (new_date, st.session_state.date_range[1])
                        else:
                            st.session_state.date_range = (st.session_state.date_range[0], new_date)
                        st.session_state.active_cal = None
                        st.rerun()

    start_date = st.session_state.date_range[0]
    end_date = st.session_state.date_range[1]
    start_ym = start_date.strftime("%Y_%m")
    end_ym = end_date.strftime("%Y_%m")

    assets_filtered = [
        a for a in assets_list
        if start_ym <= "_".join(a.split("_")[-2:]) <= end_ym
    ]
    ranged_months = sorted({"_".join(a.split("_")[-2:]) for a in assets_filtered})
    st.session_state.ranged_months_disp = [m.replace("_", "-") for m in ranged_months]

    with nav_col7:
        if st.button("🚀 " + t("generate_analysis"), key="top_generate", use_container_width=True, type="primary"):
            st.session_state.map_generated = True
            st.session_state["applied_region"] = st.session_state.get("selected_location", "erbil_shamamk")

            if st.session_state.sel_abs != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_abs
            elif st.session_state.sel_rc != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_rc
            elif st.session_state.sel_ana != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_ana
            elif st.session_state.get("map_layer_selector"):
                st.session_state["applied_map_layer"] = st.session_state["map_layer_selector"]
            else:
                st.session_state["applied_map_layer"] = None

            if st.session_state.sel_abs != "Off":
                st.session_state.current_parameter = st.session_state.sel_abs
            elif st.session_state.sel_rc != "Off":
                st.session_state.current_parameter = st.session_state.sel_rc
            elif st.session_state.sel_ana != "Off":
                st.session_state.current_parameter = st.session_state.sel_ana
            else:
                st.session_state.current_parameter = "abstraction_mm"

            st.session_state.current_date = st.session_state.date_range[0].strftime("%Y-%m")
            st.session_state.regional_summary_data = None
            st.session_state.time_series_data = None
            st.rerun()

    # ===== CUSTOM DATE RANGE TIMELINE =====
    if st.session_state.get("date_range"):
        start_dt = st.session_state.date_range[0]
        end_dt = st.session_state.date_range[1]
        start_str = start_dt.strftime("%d %b %Y").upper()
        end_str = end_dt.strftime("%d %b %Y").upper()
        timeline_html = (
            '<div style="display: flex; align-items: center; justify-content: space-between; background: #1e1e1e; border: 1px solid #444; border-radius: 20px; padding: 10px 20px; margin: 0px 0px 20px 942px; max-width: 550px; box-shadow: 0 4px 15px rgba(0,0,0,0.4);">'
            '<div style="background: #555; color: white; padding: 2px 15px; border-radius: 15px; font-weight: bold; font-size: 12px;">'
            '<span style="margin-right: 5px;">&#128197;</span> ' + start_str + '</div>'
            '<div style="flex-grow: 1; height: 4px; background: linear-gradient(90deg, #F1515E, #F1515E); margin: 0 20px; border-radius: 2px; position: relative;">'
            '<div style="position: absolute; top: -4px; left: 0; width: 12px; height: 12px; background: #F1515E; border-radius: 50%;"></div>'
            '<div style="position: absolute; top: -4px; right: 0; width: 12px; height: 12px; background: #F1515E; border-radius: 50%;"></div>'
            '</div>'
            '<div style="background: #555; color: white; padding: 2px 15px; border-radius: 15px; font-weight: bold; font-size: 12px;">'
            '<span style="margin-right: 5px;">&#128197;</span> ' + end_str + '</div>'
            '</div>'
        )
        st.markdown(timeline_html, unsafe_allow_html=True)
        st.markdown("---")

    # ===== SESSION DEFAULTS =====
    defaults = {
        "last_clicked": None,
        "map_generated": False,
        "current_parameter": "abstraction_mm",
        "current_date": None,
        "time_series_data": None,
        "current_country": None,
        "regional_summary_data": None,
        "stats_abstraction": None,
        "stats_recharge": None,
        "stats_analysis": None,
        "applied_map_layer": None,
        "applied_region": None,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default

    if st.session_state.selected_date_str is None:
        try:
            if assets_list:
                asset_dates = [d for d in (parse_asset_date(a) for a in assets_list) if d is not None]
                if asset_dates:
                    latest_date = max(asset_dates)
                    st.session_state.selected_date_str = latest_date.strftime("%Y-%m")
        except Exception:
            pass

    # ===== MAIN CONTENT =====
    with st.container():
        if not st.session_state.map_generated:
            st.markdown(f"### 📊 {t('statistics')}")
            st.markdown(f"**{t('nav_abstraction_mm')}**")
            col1, col2, col3 = st.columns(3)
            with col1: st.metric(t('minimum'), "—")
            with col2: st.metric(t('maximum'), "—")
            with col3: st.metric(t('mean'), "—")
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"**{t('nav_recharge_mm')}**")
            col4, col5, col6 = st.columns(3)
            with col4: st.metric(t('minimum'), "—")
            with col5: st.metric(t('maximum'), "—")
            with col6: st.metric(t('mean'), "—")
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"**{t('nav_analysis')}**")
            col7, col8, col9 = st.columns(3)
            with col7: st.metric(t('minimum'), "—")
            with col8: st.metric(t('maximum'), "—")
            with col9: st.metric(t('mean'), "—")
        else:
            try:
                with st.container(key="map_stats_row"):
                    map_col, stats_col = st.columns([1, 1])

                # ---- LEFT COLUMN: MAP ----
                with map_col:
                    _h_col1, _h_col2, _h_col3 = st.columns([2.3, 2.5, 1.2])

                    with _h_col1:
                        st.markdown(
                            f"<h3 style='margin:0; padding-top:4px;'>🗺️ {t('interactive_map')}</h3>",
                            unsafe_allow_html=True,
                        )

                    available_layers = []
                    if st.session_state.sel_abs != "Off":
                        available_layers.append(st.session_state.sel_abs)
                    if st.session_state.sel_rc != "Off":
                        available_layers.append(st.session_state.sel_rc)
                    if st.session_state.sel_ana != "Off":
                        available_layers.append(st.session_state.sel_ana)

                    if not available_layers:
                        available_layers = ["abstraction_mm", "recharge_mm"]

                    with _h_col2:
                        chip_cols = st.columns(len(available_layers))
                        for i, layer in enumerate(available_layers):
                            with chip_cols[i]:
                                is_selected = st.session_state.get("applied_map_layer") == layer
                                emoji = "🟢" if is_selected else "🔴"
                                if st.button(
                                    f"{emoji} {t(f'nav_{layer}')}",
                                    key=f"map_layer_chip_{layer}",
                                    use_container_width=True,
                                    type="primary" if is_selected else "secondary"
                                ):
                                    st.session_state["map_layer_selector"] = layer
                                    st.session_state["applied_map_layer"] = layer
                                    st.rerun()
                        selected_map_layer = (
                            st.session_state.get("map_layer_selector")
                            or st.session_state.get("applied_map_layer")
                            or available_layers[0]
                        )
                        st.session_state["map_layer_selector"] = selected_map_layer

                    with _h_col3:
                        if st.button(t("specify_location"), key="open_specify_location", use_container_width=True):
                            st.session_state.show_location_form = not st.session_state.get("show_location_form", False)
                            st.rerun()

                    if st.session_state.get("show_location_form", False):
                        with st.container(key="location_form_wrap"):
                            st.markdown(f"### {t('specify_location')}")
                            st.markdown("*(coordinate form — will be fully restored in Step 1C)*")

                    selected_date = datetime.strptime(st.session_state.current_date, "%Y-%m")
                    selected_year_month = selected_date.strftime("%Y_%m")

                    any_layer_on = (
                        st.session_state.sel_abs != "Off"
                        or st.session_state.sel_rc != "Off"
                        or st.session_state.sel_ana != "Off"
                        or st.session_state.get("applied_map_layer")
                    )

                    search_param = (
                        st.session_state.get("applied_map_layer")
                        or selected_map_layer
                        or available_layers[0]
                        or "abstraction_mm"
                    )

                    center_lat = float(cfg["center_lat"])
                    center_lon = float(cfg["center_lon"])
                    zoom = int(cfg["zoom"])

                    m = create_base_map(center_lat, center_lon, zoom)

                    if any_layer_on:
                        selected_asset = next(
                            (a for a in assets_filtered if search_param in a and selected_year_month in a),
                            None,
                        )
                        if selected_asset:
                            ee_image = ee.Image(selected_asset)
                            vis_params = get_vis_params(selected_map_layer, selected_asset)
                            add_ee_layer(m, ee_image, vis_params, f"{t(selected_map_layer)} {t('layer')}")
                            add_colormap(m, vis_params, selected_map_layer)
                        else:
                            st.warning(t("no_data_month"))

                    st.success("Map + stats will be fully restored in Step 1C — skeleton structure is in place.")
            except Exception as e:
                st.error(f"{t('error_map')}: {str(e)}")
