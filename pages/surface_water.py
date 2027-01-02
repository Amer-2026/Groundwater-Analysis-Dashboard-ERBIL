import ee
import folium
import pandas as pd
import streamlit as st
import traceback
from datetime import datetime
import pyproj
import mgrs
from streamlit_folium import st_folium
import uuid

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
    nav_col1, nav_col2, nav_col3, nav_col4, nav_col5, nav_col6, nav_col_range, nav_col8, nav_col9 = st.columns(
        [1, 1, 1, 1, 1, 0.8, 1, 1, 1.1]
    )

    if "selected_location" not in st.session_state:
        st.session_state.selected_location = "subnational"

    # --- Column 1: Region Dropdown (same as Groundwater) ---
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

    # --- Column 2: River / Basin Dropdown ---
    with nav_col2:
        basin_options = ["all_basins", "greater_zab", "lesser_zab", "sirwan", "khabur", "local_wadies"]
        basin_labels = [
            f"▼ {t('nav_all_basins')}",
            f"    {t('basin_greater_zab')}",
            f"    {t('basin_lesser_zab')}",
            f"    {t('basin_sirwan')}",
            f"    {t('basin_khabur')}",
            f"    {t('basin_local_wadies')}",
        ]
        current_basin = st.session_state.get("sel_basin", "all_basins")
        current_basin_idx = basin_options.index(current_basin) if current_basin in basin_options else 0

        selected_basin_label = st.selectbox(
            "River / Basin", options=basin_labels, index=current_basin_idx,
            key="basin_selector", label_visibility="collapsed",
        )
        new_basin = basin_options[basin_labels.index(selected_basin_label)]
        if new_basin != current_basin:
            st.session_state.sel_basin = new_basin
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 3: Flow & Hydrology Dropdown ---
    with nav_col3:
        flow_options = ["Off", "river_discharge", "runoff", "streamflow_anomaly", "baseflow_index"]
        flow_labels = [
            f"🔴 {t('nav_flow')} (Off)",
            f"🟢 {t('nav_river_discharge')}",
            f"🟢 {t('nav_runoff')}",
            f"🟢 {t('nav_streamflow_anomaly')}",
            f"🟢 {t('nav_baseflow_index')}",
        ]
        current_flow = st.session_state.get("sel_flow", "Off")
        current_flow_idx = flow_options.index(current_flow) if current_flow in flow_options else 0

        selected_flow_label = st.selectbox(
            "Flow & Hydrology", options=flow_labels, index=current_flow_idx,
            key="flow_selector", label_visibility="collapsed",
        )
        new_flow = flow_options[flow_labels.index(selected_flow_label)]
        if new_flow != current_flow:
            st.session_state.sel_flow = new_flow
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 4: Storage & Reservoirs Dropdown ---
    with nav_col4:
        storage_options = ["Off", "reservoir_level", "reservoir_storage", "storage_change", "inflow_outflow"]
        storage_labels = [
            f"🔴 {t('nav_storage')} (Off)",
            f"🟢 {t('nav_reservoir_level')}",
            f"🟢 {t('nav_reservoir_storage')}",
            f"🟢 {t('nav_storage_change')}",
            f"🟢 {t('nav_inflow_outflow')}",
        ]
        current_storage = st.session_state.get("sel_storage", "Off")
        current_storage_idx = storage_options.index(current_storage) if current_storage in storage_options else 0

        selected_storage_label = st.selectbox(
            "Storage & Reservoirs", options=storage_labels, index=current_storage_idx,
            key="storage_selector", label_visibility="collapsed",
        )
        new_storage = storage_options[storage_labels.index(selected_storage_label)]
        if new_storage != current_storage:
            st.session_state.sel_storage = new_storage
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 5: Water Quality Dropdown ---
    with nav_col5:
        quality_options = ["Off", "turbidity", "salinity_ec", "water_temp", "wqi"]
        quality_labels = [
            f"🔴 {t('nav_water_quality')} (Off)",
            f"🟢 {t('nav_turbidity')}",
            f"🟢 {t('nav_salinity_ec')}",
            f"🟢 {t('nav_water_temp')}",
            f"🟢 {t('nav_wqi')}",
        ]
        current_quality = st.session_state.get("sel_quality", "Off")
        current_quality_idx = quality_options.index(current_quality) if current_quality in quality_options else 0

        selected_quality_label = st.selectbox(
            "Water Quality", options=quality_labels, index=current_quality_idx,
            key="quality_selector", label_visibility="collapsed",
        )
        new_quality = quality_options[quality_labels.index(selected_quality_label)]
        if new_quality != current_quality:
            st.session_state.sel_quality = new_quality
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 6: 🌊 Floods Popover Button ---
    with nav_col6:
        with st.popover(t("floods_btn"), use_container_width=True):
            flood_options = [
                ("flood_susceptibility", t("nav_flood_susceptibility")),
                ("flood_extent", t("nav_flood_extent")),
                ("heavy_rainfall", t("nav_heavy_rainfall")),
                ("flood_risk_zones", t("nav_flood_risk_zones")),
                ("historical_floods", t("nav_historical_floods")),
            ]
            for f_key, f_label in flood_options:
                if st.button(f"🌊 {f_label}", key=f"flood_btn_{f_key}", use_container_width=True):
                    st.session_state.sel_flood = f_key
                    st.session_state.map_generated = False
                    st.session_state.applied_map_layer = None
                    st.rerun()
            if st.button(f"🔴 {t('nav_analysis')} (Off)", key="flood_btn_off", use_container_width=True):
                st.session_state.sel_flood = "Off"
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

    with nav_col8:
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

    with nav_col9:
        if st.button("🚀 " + t("generate_analysis"), key="top_generate", use_container_width=True, type="primary"):
            st.session_state.map_generated = True
            st.session_state["applied_region"] = st.session_state.get("selected_location", "erbil_shamamk")

            # Priority: Flow → Storage → Water Quality → Floods → chip
            if st.session_state.get("sel_flow", "Off") != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_flow
                st.session_state.current_parameter = st.session_state.sel_flow
            elif st.session_state.get("sel_storage", "Off") != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_storage
                st.session_state.current_parameter = st.session_state.sel_storage
            elif st.session_state.get("sel_quality", "Off") != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_quality
                st.session_state.current_parameter = st.session_state.sel_quality
            elif st.session_state.get("sel_flood", "Off") != "Off":
                st.session_state["applied_map_layer"] = st.session_state.sel_flood
                st.session_state.current_parameter = st.session_state.sel_flood
            elif st.session_state.get("map_layer_selector"):
                st.session_state["applied_map_layer"] = st.session_state["map_layer_selector"]
                st.session_state.current_parameter = st.session_state["map_layer_selector"]
            else:
                st.session_state["applied_map_layer"] = None
                st.session_state.current_parameter = "river_discharge"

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
                    # When all dropdowns are Off, still show Abstraction + Recharge chips as red (Off)
                        available_layers = ["abstraction_mm", "recharge_mm"]

                    # --- Build the chip selector (one chip per active layer) ---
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
                                    st.session_state["applied_map_layer"] = layer  # <-- NEW LINE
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

                    # This if statement MUST be aligned with _h_col1, _h_col2, and _h_col3
                    if st.session_state.get("show_location_form", False):
                        with st.container(key="location_form_wrap"):
                            st.markdown(f"### {t('specify_location')}")
                            
                            # 1. Coordinate System Selector
                            coord_type = st.radio(
                                t("select_coord_system"),
                                [t("wgs84_degrees"), t("utm_meters"), t("mgrs_grid")],
                                horizontal=True,
                                label_visibility="collapsed"
                            )
                            
                            st.markdown("<br>", unsafe_allow_html=True)
                            
                            final_lat, final_lng = None, None

                            # 2. Render inputs based on the selection
                            if coord_type == t("wgs84_degrees"):
                                col_lat, col_lng = st.columns(2)
                                with col_lat:
                                    lat_val = st.number_input(t("latitude"), min_value=-90.0, max_value=90.0, value=float(st.session_state.get("search_lat") or 36.19), step=0.00001, format="%.5f", key="wgs_lat")
                                with col_lng:
                                    lng_val = st.number_input(t("longitude"), min_value=-180.0, max_value=180.0, value=float(st.session_state.get("search_lng") or 44.01), step=0.00001, format="%.5f", key="wgs_lng")
                                final_lat, final_lng = lat_val, lng_val

                            elif coord_type == t("utm_meters"):
                                col_zone, col_hem = st.columns(2)
                                with col_zone:
                                    utm_zone = st.number_input(t("utm_zone"), min_value=1, max_value=60, value=38, step=1, key="utm_zone")
                                with col_hem:
                                    utm_hem = st.selectbox(t("hemisphere"), ["N", "S"], key="utm_hem")
                                
                                col_e, col_n = st.columns(2)
                                with col_e:
                                    easting = st.number_input(t("easting"), value=413000.0, step=10.0, key="utm_e")
                                with col_n:
                                    northing = st.number_input(t("northing"), value=4000000.0, step=10.0, key="utm_n")
                                
                                # Convert UTM to WGS84
                                try:
                                    utm_crs = f"+proj=utm +zone={utm_zone} {'+south' if utm_hem == 'S' else ''} +datum=WGS84 +units=m +no_defs"
                                    wgs84_crs = "+proj=longlat +datum=WGS84 +no_defs"
                                    transformer = pyproj.Transformer.from_crs(utm_crs, wgs84_crs, always_xy=True)
                                    final_lng, final_lat = transformer.transform(easting, northing)
                                except Exception as e:
                                    st.error(f"{t('invalid_utm')} {e}")

                            elif coord_type == t("mgrs_grid"):
                                mgrs_str = st.text_input(t("mgrs_string"), value="38SMB4130004000", key="mgrs_input")
                                try:
                                    m = mgrs.MGRS()
                                    lat_m, lon_m = m.toLatLon(mgrs_str)
                                    final_lat, final_lng = float(lat_m), float(lon_m)
                                    st.caption(f"{t('parsed_wgs84')} {final_lat:.5f}, {final_lng:.5f}")
                                except Exception:
                                    st.warning(t("invalid_mgrs"))

                            st.markdown("<br>", unsafe_allow_html=True)

                            # 3. OK and Cancel Buttons
                            col_ok, col_cancel = st.columns([1, 1])
                            with col_ok:
                                if st.button(t("ok_btn"), key="inline_ok", type="primary", use_container_width=True):
                                    if final_lat is not None and final_lng is not None:
                                        st.session_state.search_lat = final_lat
                                        st.session_state.search_lng = final_lng
                                        st.session_state.search_pending = True
                                        st.session_state.show_location_form = False
                                        st.rerun()
                                    else:
                                        st.error(t("could_not_convert"))
                            with col_cancel:
                                if st.button(t("cancel_btn"), key="inline_cancel", use_container_width=True):
                                    st.session_state.show_location_form = False
                                    st.rerun()

                    selected_date = datetime.strptime(st.session_state.current_date, "%Y-%m")
                    selected_year_month = selected_date.strftime("%Y_%m")

                    # ===== Check if ANY layer is active =====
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
                    

                    if search_param == "recharge_mm":
                        search_param = "recharge"
                    elif search_param == "aeti":
                        search_param = "aeti"
                    elif search_param == "pet":
                        search_param = "pet"
                    elif search_param == "precip":
                        search_param = "precip"
                    elif search_param == "pwl":
                        search_param = "pwl"

                    # ===== Build the base map (always) =====
                    center_lat = float(cfg["center_lat"])
                    center_lon = float(cfg["center_lon"])
                    zoom = int(cfg["zoom"])

                    if st.session_state.get("search_pending"):
                        _search_lat = st.session_state.get("search_lat", center_lat)
                        _search_lng = st.session_state.get("search_lng", center_lon)
                        center_lat = float(_search_lat)
                        center_lon = float(_search_lng)
                        zoom = 15

                    m = create_base_map(center_lat, center_lon, zoom)

                    # ===== Raster layer (only if any layer is On) =====
                    if any_layer_on:
                        selected_asset = next(
                            (
                                a
                                for a in assets
                                if search_param in a and selected_year_month in a
                            ),
                            None,
                        )

                        if selected_asset:
                            ee_image = ee.Image(selected_asset)

                            opacity = st.session_state.get("opacity", 0.7)
                            vis_params = get_vis_params(selected_map_layer, selected_asset)
                            vis_params["opacity"] = opacity

                            # 1. Draw the image layer first
                            add_ee_layer(
                                m,
                                ee_image,
                                vis_params,
                                f"{t(selected_map_layer)} {t('layer')}",
                            )
                            add_colormap(m, vis_params, selected_map_layer)
                        else:
                            st.warning(t("no_data_month"))

                    # ===== Boundary (always drawn, even when no raster) =====
                    # Use the applied region (deferred until Generate Analysis)
                    applied_region = st.session_state.get("applied_region") or st.session_state.get("selected_location", "erbil_shamamk")
                    regions_cfg = cfg.get("regions", {})
                    region_info = regions_cfg.get(applied_region, {})
                    boundary_asset = region_info.get("boundary_asset", cfg.get("boundary_asset"))

                    if boundary_asset:
                        try:
                            boundary_fc = ee.FeatureCollection(boundary_asset)
                            simplified_fc = boundary_fc.map(lambda f: f.simplify(maxError=50))
                            geojson_data = simplified_fc.getInfo()

                            folium.GeoJson(
                                geojson_data,
                                name="Region Boundary",
                                style_function=lambda x: {
                                    "color": "#000000",
                                    "weight": 4,
                                    "fillColor": "rgba(168, 243, 104, 0.1)",
                                    "fillOpacity": 0.1,
                                    "smoothFactor": 2,
                                }
                            ).add_to(m)

                            # Compute bounding box → zoom the map to fit the region
                            coords_all = []

                            def _collect_coords(geom):
                                if isinstance(geom, list):
                                    if len(geom) == 2 and isinstance(geom[0], (int, float)):
                                        coords_all.append(geom)
                                    else:
                                        for g in geom:
                                            _collect_coords(g)

                            for feature in geojson_data.get("features", []):
                                _collect_coords(feature.get("geometry", {}).get("coordinates", []))

                            if coords_all:
                                lons = [c[0] for c in coords_all]
                                lats = [c[1] for c in coords_all]
                                bbox = [[min(lats), min(lons)], [max(lats), max(lons)]]
                                m.fit_bounds(bbox)

                        except Exception as e:
                            st.warning(f"Could not load boundary: {e}")

                    # ===== Search marker =====
                    if st.session_state.get("search_pending"):
                        folium.Marker(
                            location=[
                                st.session_state.get("search_lat"),
                                st.session_state.get("search_lng"),
                            ],
                            popup=f"Searched: {st.session_state.get('search_lat'):.5f}, {st.session_state.get('search_lng'):.5f}",
                            tooltip="Searched location",
                            icon=folium.Icon(color="red", icon="map-marker", prefix="fa"),
                        ).add_to(m)

                    st.session_state["search_pending"] = False
                    folium.LayerControl().add_to(m)

                    map_data = st_folium(
                        m,
                        width=None,
                        height=790,
                        returned_objects=["all_drawings"],
                    )

                    drawings = map_data.get("all_drawings") or []
                    latest = None
                    for d in reversed(drawings):
                        geom = (d or {}).get("geometry") or {}
                        if geom.get("type") in ("Point", "LineString", "Polygon"):
                            latest = d
                            break

                    if latest:
                        geom = latest["geometry"]
                        geom_type = geom["type"]
                        coords = geom["coordinates"]

                        import hashlib as _hashlib
                        _sig_input = f"{geom_type}:{coords}"
                        signature = _hashlib.md5(_sig_input.encode("utf-8")).hexdigest()

                        if st.session_state.get("_selection_signature") != signature:
                            st.session_state["_selection_signature"] = signature

                            st.session_state["current_selection"] = {
                                "type": geom_type,
                                "coordinates": coords,
                            }

                            st.session_state.time_series_data = None
                            st.session_state.regional_summary_data = None

                            sel_geom = selection_to_ee_geometry({
                                "type": geom_type,
                                "coordinates": coords,
                            })

                            if sel_geom is not None:
                                try:
                                    _ts = _time_series_for_geometry(
                                        sel_geom,
                                        st.session_state.current_parameter,
                                        tuple(assets_filtered),
                                        scale=100,
                                    )
                                    st.session_state.time_series_data = _ts
                                except Exception as e:
                                    st.warning(f"Could not compute time series for shape: {e}")
                                    st.session_state.time_series_data = None

                                if geom_type == "Point":
                                    lng, lat = coords[0], coords[1]
                                    st.session_state.last_clicked = {"lat": lat, "lng": lng}
                                else:
                                    if geom_type == "LineString":
                                        first = coords[0]
                                    elif geom_type == "Polygon":
                                        first = coords[0][0]
                                    else:
                                        first = coords[0]
                                    st.session_state.last_clicked = {"lat": first[1], "lng": first[0]}

                    # ==========================================
                    # TIME SERIES CHART (Moved to Right Side)
                    # ==========================================
                    st.markdown(f'<div class="time-series-section" style="margin-top: 20px;"><h3>📈 {t("time_series_analysis")} <span class="click-message">({t("click_map")})</span></h3></div>', unsafe_allow_html=True)

                    center_lat = float(cfg["center_lat"])
                    center_lon = float(cfg["center_lon"])

                    if st.session_state.time_series_data:
                        clicked_lat = st.session_state.last_clicked["lat"]
                        clicked_lng = st.session_state.last_clicked["lng"]

                        csv_data = to_csv_bytes(st.session_state.time_series_data)
                        filename = f"{cfg['key']}_{st.session_state.current_parameter}_timeseries_{clicked_lat:.4f}_{clicked_lng:.4f}.csv"

                        fig = create_time_series_plot(
                            st.session_state.time_series_data,
                            st.session_state.current_parameter,
                            clicked_lat,
                            clicked_lng,
                            csv_data=csv_data,
                            filename=filename,
                        )

                        st.plotly_chart(fig, use_container_width=True, key=f"ts_chart_data_{uuid.uuid4().hex[:8]}")

                        with st.expander(t("raw_data")):
                            st.dataframe(pd.DataFrame(st.session_state.time_series_data))
                    else:
                        fig = create_empty_time_series_plot(
                            st.session_state.current_parameter,
                            center_lat,
                            center_lon
                        )
                        st.plotly_chart(fig, use_container_width=True, key=f"ts_chart_empty_{uuid.uuid4().hex[:8]}")

                # ---- RIGHT COLUMN: STATISTICS ----
                with stats_col:
                    st.markdown(
                        f'<div class="stats-section" style="margin-top:-25px;"><h3 style="margin-top:-25px; padding-top:0;">📊 {t("statistics")}</h3></div>',
                        unsafe_allow_html=True,
                    )
                    # Helper function to calculate and render stats for a specific parameter
                    def render_stats_for_parameter(param_key, label_text):
                        if param_key == "Off":
                            return
                            
                        st.markdown(f"**{label_text}**")
                        
                        # Find the asset for this specific parameter
                        search_p = param_key
                        if param_key in ["recharge_mm", "recharge_m3"]: 
                            search_p = "recharge"
                        
                        # Get the current selected date
                        selected_date = datetime.strptime(st.session_state.current_date, "%Y-%m")
                        selected_ym = selected_date.strftime("%Y_%m")
                        
                        # Find the specific asset for this parameter and month
                        asset = next((a for a in assets_filtered if search_p in a and selected_ym in a), None)
                        
                        if not asset:
                            st.warning(f"No data for {label_text} this month.")
                            return

                        img = ee.Image(asset)
                        
                        try:
                            # Use drawn shape if exists, else whole image
                            selection_geom = selection_to_ee_geometry(st.session_state.get("current_selection"))
                            geom_to_use = selection_geom if selection_geom else img.geometry()

                            stats = img.reduceRegion(
                                reducer=ee.Reducer.mean().combine(ee.Reducer.minMax(), None, True),
                                geometry=geom_to_use,
                                scale=1000,
                                maxPixels=1e9,
                            ).getInfo()
                            
                            prefix = next((k[: -len("_mean")] for k in stats if k.endswith("_mean")), "b1")
                            min_val = stats.get(f"{prefix}_min")
                            max_val = stats.get(f"{prefix}_max")
                            mean_val = stats.get(f"{prefix}_mean")

                            c1, c2, c3 = st.columns(3)
                            with c1: st.metric(t('minimum'), f"{min_val:.2f}" if isinstance(min_val, (int, float)) else "—")
                            with c2: st.metric(t('maximum'), f"{max_val:.2f}" if isinstance(max_val, (int, float)) else "—")
                            with c3: st.metric(t('mean'), f"{mean_val:.2f}" if isinstance(mean_val, (int, float)) else "—")
                            
                            st.markdown("<br>", unsafe_allow_html=True) # Spacing between sections
                            
                        except Exception as e:
                            st.error(f"{t('error_statistics')} ({label_text}): {str(e)}")

                    # 1. Render Abstraction Stats
                    abs_label = t("nav_abstraction_mm") if "mm" in st.session_state.sel_abs else t("nav_abstraction_m3")
                    render_stats_for_parameter(st.session_state.sel_abs, abs_label)

                    # 2. Render Recharge Stats
                    rc_label = t("nav_recharge_mm") if "mm" in st.session_state.sel_rc else t("nav_recharge_m3")
                    render_stats_for_parameter(st.session_state.sel_rc, rc_label)

                    # 3. Render Analysis Stats
                    if st.session_state.sel_ana != "Off":
                        ana_label = t(f"nav_{st.session_state.sel_ana}")
                        render_stats_for_parameter(st.session_state.sel_ana, ana_label)

                    # ---- Regional Monthly Summary (AUTOMATICALLY OPENS) ----
                    st.markdown(f'<div class="regional-summary-section"><h3>📊 {t("regional_summary")}</h3></div>', unsafe_allow_html=True)

                    for param_key in [st.session_state.sel_abs, st.session_state.sel_rc, st.session_state.sel_ana]:
                        if param_key == "Off":
                            continue

                        # Translate the dropdown name to the Earth Engine asset name
                        search_key = param_key
                        if param_key in ["recharge_mm", "recharge_m3"]:
                            search_key = "recharge"
                        elif param_key in ["wsi", "water_balance", "irrigation", "aeti", "pet", "precip", "pwl"]:
                            search_key = param_key

                        # Fetch the data based on the date range
                        if st.session_state.date_range:
                            start_ym = st.session_state.date_range[0].strftime("%Y_%m")
                            end_ym = st.session_state.date_range[1].strftime("%Y_%m")
                            ranged_assets = [
                                a for a in assets_filtered
                                if start_ym <= "_".join(a.split("_")[-2:]) <= end_ym
                            ]
                        else:
                            ranged_assets = assets_filtered

                        # Get the summary data from GEE
                        with st.spinner(t("computing")):
                            summary = get_regional_summary(
                                search_key,
                                tuple(ranged_assets),
                                int(cfg.get("native_scale_m", 20)),
                            )

                        if summary:
                            csv_data = to_csv_bytes(summary, value_col="mean")
                            filename = f"{cfg['key']}_{param_key}_regional_summary.csv"

                            fig = create_regional_summary_plot(
                                summary,
                                param_key,
                                button_text="📥 Download as CSV",
                            )

                            # Unique key for each chart to prevent Streamlit crashes
                            unique_key = f"regional_chart_{param_key}_{uuid.uuid4().hex[:8]}"
                            st.plotly_chart(fig, use_container_width=True, key=unique_key)

                            with st.expander(t("raw_data")):
                                st.dataframe(pd.DataFrame(summary))
                        else:
                            st.info(f"No regional summary data available for {param_key}")

                    # ===== If no layer is active, show a placeholder message =====
                    _any_layer_on = (
                        st.session_state.sel_abs != "Off"
                        or st.session_state.sel_rc != "Off"
                        or st.session_state.sel_ana != "Off"
                    )

                    if not _any_layer_on:
                        st.markdown(
                            '<div style="background-color: #1a0a2e; color: #ffffff; '
                            'padding: 20px; border-radius: 8px; text-align: center; '
                            'border: 1px solid #B429F9; font-weight: 600;">'
                            '📊 Select a layer (Abstraction, Recharge, or Analysis) to view the Regional Monthly Summary'
                            '</div>',
                            unsafe_allow_html=True
                        )

            except Exception as e:
                st.error(f"{t('error_map')}: {str(e)}")
                st.error(traceback.format_exc())
