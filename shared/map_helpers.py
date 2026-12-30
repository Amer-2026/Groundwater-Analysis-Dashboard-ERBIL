import folium
import ee
import streamlit as st
from datetime import datetime
from folium.plugins import Fullscreen, MousePosition, Draw

from shared.translations import t


def create_base_map(center_lat, center_lon, zoom):
    """Base map with 4 options: Satellite (default), Streets, Terrain, Humanitarian."""
    m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom,
                   control_scale=True, tiles=None)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="🛰️ Satellite",
        overlay=False,
        control=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        attr="OpenStreetMap",
        name="🗺️ Streets",
        overlay=False,
        control=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="⛰️ Terrain",
        overlay=False,
        control=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
        attr="Humanitarian OSM",
        name="🌐 Humanitarian",
        overlay=False,
        control=True,
    ).add_to(m)

    Fullscreen(position="topleft", force_separate_button=True).add_to(m)
    Draw(
        export=False,
        position="topleft",
        draw_options={
            "polyline": {"shapeOptions": {"color": "#e81cff", "weight": 3}},
            "polygon": {"shapeOptions": {"color": "#e81cff", "fillColor": "#e81cff", "fillOpacity": 0.2, "weight": 3}},
            "rectangle": {"shapeOptions": {"color": "#e81cff", "fillColor": "#e81cff", "fillOpacity": 0.2, "weight": 3}},
            "circle": {"shapeOptions": {"color": "#e81cff", "fillColor": "#e81cff", "fillOpacity": 0.2, "weight": 3}},
            "marker": {},
        },
        edit_options={"edit": True, "remove": True},
    ).add_to(m)

    formatter = "function(num) {return L.Util.formatNum(num, 4) + '°';};"
    MousePosition(
        position="bottomleft",
        separator=" | ",
        prefix="Lat/Lon:",
        num_digits=4,
        lat_formatter=formatter,
        lng_formatter=formatter,
    ).add_to(m)

    border_css = """
    <style>
    .folium-map {
        border: 2px solid #444444 !important;
        border-radius: 0px !important;
        box-shadow: none !important;
    }
    .leaflet-control-attribution { display: none !important; }
    .leaflet-bottom.leaflet-right { display: none !important; }
    .leaflet-draw-toolbar a { border-radius: 6px !important; margin-bottom: 3px !important; box-shadow: 0 1px 4px rgba(0, 0, 0, 0.3) !important; }
    .leaflet-draw-toolbar a:hover { box-shadow: 0 0 10px rgba(232, 28, 255, 0.7) !important; }
    .leaflet-draw-toolbar a.leaflet-draw-toolbar-button-enabled { box-shadow: 0 0 12px rgba(232, 28, 255, 0.9) !important; outline: 2px solid #e81cff !important; }
    .leaflet-draw-draw-marker { background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23f1515e'><path d='M12 2C8.1 2 5 5.1 5 9c0 5.3 7 13 7 13s7-7.7 7-13c0-3.9-3.1-7-7-7zm0 9.5a2.5 2.5 0 110-5 2.5 2.5 0 010 5z'/></svg>") !important; background-size: 22px 22px !important; background-position: center !important; background-repeat: no-repeat !important; background-color: #ffffff !important; }
    .leaflet-draw-draw-circle { background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23FF6B9D' stroke-width='2.5'><circle cx='12' cy='12' r='8'/></svg>") !important; background-size: 22px 22px !important; background-position: center !important; background-repeat: no-repeat !important; background-color: #ffffff !important; }
    .leaflet-draw-draw-rectangle { background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%232b2b2b'><rect x='4' y='6' width='16' height='12'/></svg>") !important; background-size: 22px 22px !important; background-position: center !important; background-repeat: no-repeat !important; background-color: #ffffff !important; }
    .leaflet-draw-draw-polygon { background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234263EB'><polygon points='12,3 21,9 17,20 7,20 3,9'/></svg>") !important; background-size: 22px 22px !important; background-position: center !important; background-repeat: no-repeat !important; background-color: #ffffff !important; }
    .leaflet-container { cursor: grab !important; }
    .leaflet-container.leaflet-dragging { cursor: grabbing !important; }
    .leaflet-container.leaflet-grab { cursor: grab !important; }
    .leaflet-container.leaflet-grabbing { cursor: grabbing !important; }
    .leaflet-container.leaflet-crosshair, .leaflet-container.leaflet-crosshair .leaflet-interactive, .leaflet-touch .leaflet-bar a, .leaflet-draw-edit-remove + .leaflet-draw-toolbar a, .leaflet-container.leaflet-draw-edit-remove-active, .leaflet-container.leaflet-draw-edit-edit-active, .leaflet-container.leaflet-draw-edit-remove-active .leaflet-interactive, .leaflet-container.leaflet-draw-edit-edit-active .leaflet-interactive { cursor: default !important; }
    </style>
    """
    m.get_root().html.add_child(folium.Element(border_css))

    return m


def add_ee_layer(map_obj, ee_image, vis_params, name):
    """Add an Earth Engine image as a tile layer on a folium map"""
    map_id_dict = ee_image.getMapId(vis_params)
    folium.TileLayer(
        tiles=map_id_dict["tile_fetcher"].url_format,
        attr="Google Earth Engine",
        name=name,
        overlay=True,
        control=True,
        opacity=vis_params.get("opacity", 1.0),
    ).add_to(map_obj)
    return map_obj


PALETTES = {
    "abstraction_mm": ["#2b83ba", "#abdda4", "#ffffbf", "#fdae61", "#d7191c"],
    "abstraction_m3": ["#313695", "#4575b4", "#74add1", "#abd9e9", "#e0f3f8",
                        "#ffffbf", "#fee090", "#fdae61", "#f46d43", "#d73027"],
    "recharge_mm": ["#a50026", "#d73027", "#f46d43", "#fdae61", "#fee08b",
                  "#ffffbf", "#d9ef8b", "#a6d96a", "#66bd63", "#1a9850"],
    "aeti": ["#ffffcc", "#c2e699", "#78c679", "#31a354", "#006837"],
    "pet": ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#d95f0e"],
    "precip": ["#f7fbff", "#c6dbef", "#6baed6", "#2171b5", "#08306b"],
    "pwl": ["#f7f4f9", "#d4b9da", "#c994c7", "#df65b0", "#ce1256"],
}

UNITS = {
    "abstraction_mm": "mm/month",
    "abstraction_m3": "m³/month",
    "recharge_mm": "mm/month",
    "aeti": "mm/month",
    "pet": "mm/month",
    "precip": "mm/month",
    "pwl": "mm/month",
}


@st.cache_data(ttl=3600)
def get_image_min_max(asset_id):
    """Min/max of an image asset (cached — one server call per asset)"""
    img = ee.Image(asset_id)
    valid_img = img.updateMask(img.neq(0))
    minmax = valid_img.reduceRegion(
        reducer=ee.Reducer.minMax(),
        geometry=img.geometry(),
        scale=1000,
        maxPixels=1e9,
        bestEffort=True
    ).getInfo()
    min_key = next((key for key in minmax if key.endswith("_min")), None)
    max_key = next((key for key in minmax if key.endswith("_max")), None)
    min_val = minmax.get(min_key) if min_key else None
    max_val = minmax.get(max_key) if max_key else None
    if min_val is None or max_val is None or min_val == max_val:
        return 0, 100
    return min_val, max_val


def get_vis_params(parameter, asset_id):
    palette = PALETTES.get(parameter, PALETTES["abstraction_mm"])
    if parameter == "recharge_mm":
        return {"min": 0, "max": 100, "palette": palette}
    min_val, max_val = get_image_min_max(asset_id)
    return {"min": min_val, "max": max_val, "palette": palette}


def selection_to_ee_geometry(selection):
    """Convert a stored drawing (session state) to an Earth Engine Geometry."""
    if not selection:
        return None
    geom_type = selection.get("type")
    coords = selection.get("coordinates")
    if not geom_type or not coords:
        return None
    try:
        if geom_type == "Point":
            lng, lat = coords[0], coords[1]
            return ee.Geometry.Point([lng, lat]).buffer(100).bounds()
        if geom_type == "LineString":
            return ee.Geometry.LineString(coords).buffer(50).bounds()
        if geom_type == "Polygon":
            return ee.Geometry.Polygon(coords)
        if geom_type == "Rectangle":
            return ee.Geometry.Polygon(coords)
        if geom_type == "Circle":
            return ee.Geometry.Polygon(coords)
    except Exception as e:
        st.warning(f"Could not convert selection to geometry: {e}")
        return None
    return None


def add_colormap(m, vis_params, parameter):
    """Render a custom HTML legend with title on top, units, and clean styling."""
    title = t(parameter)

    palette = vis_params["palette"]
    vmin = vis_params["min"]
    vmax = vis_params["max"]
    n = len(palette)
    num_ticks = 5
    tick_values = [vmin + (vmax - vmin) * i / (num_ticks - 1) for i in range(num_ticks)]

    vertical_stops = ", ".join(
        f"{color} {int(i * 100 / (n - 1))}%"
        for i, color in enumerate(reversed(palette))
    )

    tick_labels = "".join(
        f'<div style="margin: 4px 0;">{v:,.0f}</div>'
        for v in reversed(tick_values)
    )

    legend_html = f"""
    <div style="
        position: absolute;
        top: 50%;
        right: 10px;
        transform: translateY(-50%);
        background: transparent;
        border: none;
        padding: 0;
        z-index: 999;
        font-family: 'Source Sans Pro', 'Segoe UI', Arial, sans-serif;
        text-shadow: 1px 1px 2px rgba(255,255,255,0.8);
        display: flex;
        flex-direction: row;
        align-items: center;
        gap: 8px;
    ">
        <div style="
            color: #000000;
            font-weight: 700;
            font-size: 18px;
            writing-mode: vertical-rl;
            transform: rotate(180deg);
            text-align: center;
        ">{title}</div>

        <div style="
            height: 280px;
            width: 12px;
            border-radius: 3px;
            border: 1px solid rgba(0, 0, 0, 0.5);
            background: linear-gradient(to top, {vertical_stops});
        "></div>

        <div style="
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            height: 280px;
            color: #000000;
            font-size: 14px;
            font-weight: 700;
            text-align: left;
        ">
            {tick_labels}
        </div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    # ==================== Analysis helpers ====================
def _collection_with_dates(assets, parameter):
    """ImageCollection of one parameter with time_start parsed from asset names"""
    parameter_assets = [a for a in assets if parameter in a]
    images = ee.ImageCollection.fromImages([ee.Image(a) for a in parameter_assets])

    def add_date(img):
        parts = ee.String(img.get("system:id")).split("_")
        year = ee.Number.parse(parts.get(-2))
        month = ee.Number.parse(parts.get(-1))
        return img.set("system:time_start", ee.Date.fromYMD(year, month, 1).millis())

    return images.map(add_date).sort("system:time_start")


def _time_series_for_geometry(ee_geom, parameter, assets, scale=100):
    """Monthly mean of `parameter` over an arbitrary Earth Engine geometry."""
    images = _collection_with_dates(assets, parameter)

    def compute_mean(img):
        return ee.Feature(
            None,
            {
                "date": img.get("system:time_start"),
                "value": img.reduceRegion(
                    reducer=ee.Reducer.mean(),
                    geometry=ee_geom,
                    scale=scale,
                    maxPixels=1e9,
                ).values().get(0),
            },
        )

    results = images.map(compute_mean).getInfo()
    processed = []
    for feature in results["features"]:
        props = feature["properties"]
        if props["value"] is not None:
            processed.append(
                {
                    "date": datetime.fromtimestamp(props["date"] / 1000),
                    "value": float(props["value"]),
                }
            )
    processed.sort(key=lambda x: x["date"])
    return processed


@st.cache_data(ttl=3600, show_spinner=False)
def get_regional_summary(parameter, assets, scale):
    """Mean value of `parameter` over the whole study area, for every month"""
    images = _collection_with_dates(assets, parameter)

    def region_mean(img):
        mean = img.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=img.geometry(),
            scale=1000,
            maxPixels=1e12,
            bestEffort=True
        ).values().get(0)
        return ee.Feature(None, {"date": img.get("system:time_start"), "mean": mean})

    results = images.map(region_mean).getInfo()
    rows = []
    for feature in results["features"]:
        props = feature["properties"]
        if props.get("mean") is not None:
            rows.append(
                {
                    "date": datetime.fromtimestamp(props["date"] / 1000),
                    "mean": float(props["mean"]),
                }
            )
    rows.sort(key=lambda x: x["date"])
    return rows


@st.cache_data(ttl=3600)
def get_time_series_data(point, parameter, assets):
    """Monthly values of `parameter` at a clicked point. point = [lat, lon]"""
    ee_geom = ee.Geometry.Point([point[1], point[0]])
    return _time_series_for_geometry(ee_geom, parameter, assets, scale=30)
