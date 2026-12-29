import json
import traceback
from datetime import datetime

import ee
import streamlit as st

from shared.translations import t


def initialize_ee():
    try:
        if hasattr(st.secrets, "gee_credentials"):
            credentials_dict = dict(st.secrets["gee_credentials"])
            credentials = ee.ServiceAccountCredentials(
                credentials_dict["client_email"],
                key_data=json.dumps(credentials_dict),
            )
            project_id = credentials_dict.get("project_id")
            ee.Initialize(credentials, project=project_id)
        else:
            ee.Initialize()
        ee.Number(1).getInfo()
        return True
    except Exception as e:
        st.error(f"{t('ee_init_error')}: {e}")
        st.error(traceback.format_exc())
        return False


@st.cache_resource(ttl=3600)
def get_ee_assets(asset_path):
    """List image asset ids inside an Earth Engine folder"""
    try:
        assets = ee.data.listAssets({"parent": asset_path})
        return [asset["id"] for asset in assets["assets"]]
    except Exception as e:
        st.error(f"{t('error_get_assets')}: {str(e)}")
        return []


def parse_asset_date(asset_id):
    """Parse date from asset ID (format: <parameter>_<YYYY>_<MM>)"""
    try:
        parts = asset_id.split("_")
        year, month = parts[-2], parts[-1]

        # Check if the last two parts are actually numbers (Year and Month)
        if not (year.isdigit() and month.isdigit()):
            # If it's not a date (e.g., a shapefile name), skip it silently
            return None

        return datetime.strptime(f"{year}-{month}-01", "%Y-%m-%d")
    except Exception:
        return None
