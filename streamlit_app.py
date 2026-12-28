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

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        return ""

# ==================== Translations ====================
TRANSLATIONS = {
    "en": {
        "page_title": "Groundwater Analysis",
        "dashboard_header": "Dashboard for groundwater, surface water, and dam analysis across the Kurdistan Region",
        "country": "Country / Area",
        "ee_init_failed": "Failed to initialize Earth Engine. Please check your credentials.",
        "ee_init_critical": "Critical Error Initializing Earth Engine",
        "ee_init_default": "Earth Engine initialized with default credentials",
        "ee_verify_failed": "Earth Engine verification failed",
        "ee_init_error": "Earth Engine initialization failed",
        "control_panel": "Control Panel",
        "location_settings": "📍 Location Settings",
        "latitude": "Latitude",
        "longitude": "Longitude",
        "zoom_level": "Zoom Level",
        "data_selection": "Data Selection",
        "parameter": "Parameter",
        "parameter_help": "Choose the parameter to visualize",
        "no_assets": "No assets found in the specified path. Please verify the path and permissions.",
        "no_dates": "No valid dates found in assets",
        "month": "Month",
        "visual_settings": "🎨 Visual Settings",
        "layer_opacity": "Layer Opacity",
        "generate_map": "Generate Map",
        "error_asset": "Error in asset handling",
        "interactive_map": "Interactive Map",
        "no_data_month": "No data available for selected month and parameter",
        "statistics": "Statistics",
        "time_series_analysis": "Time Series Analysis",
        "click_map": "📌 Click on the map to view time series data for that location",
        "error_map": "Error generating map",
        "welcome_title": "Welcome to the Groundwater Analysis Dashboard",
        "welcome_text": "Select parameters and click 'Generate Map' to begin your analysis",
        "about_tool": "ℹ️ About This Tool",
        "about_text": """This dashboard provides comprehensive groundwater analysis capabilities:

- 🌍 **Interactive Visualization**: View monthly groundwater data on an interactive map
- 📊 **Statistical Analysis**: Access key statistics for the selected parameter
- 📈 **Time Series Analysis**: Click any location to view historical trends
- 📥 **Data Export**: Download time series and al summaries as CSV
- 🎨 **Customizable Display**: Adjust visualization parameters to your needs

Data sources: FAO WaPOR v3 (actual evapotranspiration), CHIRPS (rainfall),
OpenLandMap (soil properties), processed in Google Earth Engine.

For support or more information, please contact the development team.""",
        "layer_statistics": "Layer Statistics",
        "minimum": "Minimum",
        "maximum": "Maximum",
        "mean": "Mean",
        "error_statistics": "Error calculating statistics",
        "no_data_location": "No data available for this location",
        "date": "Date",
        "time_series_title": "Time Series for {parameter} at ({lat}, {lon})",
        "legend": "{parameter} Legend",
        "layer": "Layer",
        "abstraction_mm": "Abstraction (mm)",
        "abstraction_m3": "Abstraction (m³)",
        "recharge_mm": "Recharge (mm)",
        "recharge_m3": "Recharge (m³)",
        "error_get_assets": "Error in get_ee_assets",
        "error_parse_date": "Error parsing date from asset",
        "value_label": "Value",
        "download_csv": "📥 Download as CSV",
        "regional_summary": "Regional Monthly Summary",
        "compute_summary": "Compute regional summary",
        "summary_help": "Average value over the whole study area for every month (may take up to a minute)",
        "summary_title": "Regional mean {parameter} per month",
        "computing": "Computing... this may take a minute",
        "raw_data": "View Raw Data",
        "nav_abstraction_mm": "Abstraction (mm)",
        "nav_abstraction_m3": "Abstraction (m³)",
        "nav_recharge_mm": "Recharge (mm)",
        "nav_recharge_m3": "Recharge (m³)",
        "nav_region": "Region",
        "nav_subnational": "Sub-National",
        "nav_national": "National",
        "nav_analysis": "Analysis",
        "nav_wsi": "Water Stress Index",
        "nav_water_balance": "Water Balance",
        "nav_climate_et": "Climate / ET",
        "nav_irrigation": "Irrigation Efficiency",
        "nav_aeti": "Actual Evapotranspiration (AETI)",
        "nav_pet": "Potential Evapotranspiration (PET)",
        "nav_precip": "Precipitation",
        "nav_pwl": "Potential Water Loss (PWL)",
        "nav_download": "Download",
        "btn_reset": "🔄 Reset",
        "info_btn": "ℹ️ Info",
        "data_status": "Data Status",
        "active_months": "Active Months",
        "last_update": "Last Update",
        "select_date": "Select Date",
        "select_date_range": "Select Date Range",
        "generate_analysis": "Generate Analysis",
        "welcome_subtitle": "✨ Welcome! Select parameters and click 'Generate Map' to begin your analysis.",
        "click_to_view": "Click on the map to view time series data",
        "download_data": "📥 Download Data",
        "download_report": "📄 Download Report",
        "map_layer_selector": "Map Display Layer",
        "city_erbil": "Erbil-Shamamk",
        "city_duhok": "Duhok",
        "city_hawler": "Hawler-Erbil",
        "city_sulaimaniy": "Sulaimaniy",
        "city_halabja": "Halabja",
        "about_video": "Rain to Groundwater - English.mp4",
        "donate_tool": "💝 Donate",
        "donate_text": """Your generous contribution is essential to advancing this dashboard for groundwater, surface water, and dam analysis across the Kurdistan Region. By supporting this work, you help establish a vital monitoring tool for the region — a cornerstone of Iraq's overall water system.

Every contribution, no matter the size, drives meaningful change toward sustainable water management and informed decision-making. Thank you for making a difference.""",
        "contact_tool": "📞 Contact Us",
        "contact_text": """**📧 Email:**  
[amer.khudhur1@gmail.com](mailto:amer.khudhur1@gmail.com)

**📍 Address:**  
Iraq — Erbil

**📱 Mobile:**  
+964 750 406 5024

**💬 WhatsApp:**  
+964 750 406 5024

**🔗 LinkedIn:**  
[linkedin.com/in/amer-khudhur](https://www.linkedin.com/in/amer-khudhur)""",
         "related_resources": "🔗 Related Resources",
                "specify_location": "📍 Specify Location",
        "select_coord_system": "Select Coordinate System",
        "wgs84_degrees": "WGS84 (Decimal Degrees)",
        "utm_meters": "UTM (Meters)",
        "mgrs_grid": "MGRS (Military Grid)",
        "latitude": "Latitude",
        "longitude": "Longitude",
        "utm_zone": "UTM Zone (1-60)",
        "hemisphere": "Hemisphere",
        "easting": "Easting (m)",
        "northing": "Northing (m)",
        "mgrs_string": "MGRS String (e.g., 38SMB4130004000)",
        "ok_btn": "✅ OK",
        "cancel_btn": "❌ Cancel",
        "parsed_wgs84": "Parsed WGS84:",
        "invalid_utm": "Invalid UTM coordinates:",
        "invalid_mgrs": "Invalid MGRS string. Please ensure it includes the Zone, Band, Grid Square, and an even number of digits (e.g., 38SMB4130004000).",
        "could_not_convert": "Could not convert coordinates. Please check your input.",
        "me_tool": "📊 M&E Water Resources",
        "me_text": """**Monitoring & Evaluation — Water Resources**

**Monitoring** tracks routine data (water levels, abstraction, storage, functionality, spending).
**Evaluation** periodically assesses outcomes, equity, and sustainability.

- 🏞️ **Groundwater** — abstraction vs. recharge, aquifer storage, water quality
- 🌊 **Surface Water** — river flow, reservoir levels, water allocation, quality
- 🏗️ **Dams** — storage, structural safety, functionality, sedimentation

**Cross-cutting:** equity of access · sustainability over time · financial and operational performance

*Contact the team to contribute M&E data or review the full framework.*""",
        "tab_groundwater": "GROUNDWATER",
        "tab_surface_water": "SURFACE WATER",
        "tab_dams": "DAMS",
    },
    "ar": {
        "page_title": "تحليل المياه الجوفية",
        "dashboard_header": "لوحة تحليل المياه الجوفية — منطقة أربيل",
        "country": "الدولة / المنطقة",
        "ee_init_failed": "فشل تهيئة محرك الأرض. يرجى التحقق من بيانات الاعتماد.",
        "ee_init_critical": "خطأ حرج في تهيئة محرك الأرض",
        "ee_init_default": "تم تهيئة محرك الأرض ببيانات الاعتماد الافتراضية",
        "ee_verify_failed": "فشل التحقق من محرك الأرض",
        "ee_init_error": "فشل تهيئة محرك الأرض",
        "control_panel": "لوحة التحكم",
        "location_settings": "📍 إعدادات الموقع",
        "latitude": "خط العرض",
        "longitude": "خط الطول",
        "zoom_level": "مستوى التكبير",
        "data_selection": "اختيار البيانات",
        "parameter": "المعامل",
        "parameter_help": "اختر المعامل للتصور",
        "no_assets": "لم يتم العثور على أصول في المسار المحدد. يرجى التحقق من المسار والأذونات.",
        "no_dates": "لم يتم العثور على تواريخ صالحة في الأصول",
        "month": "الشهر",
        "visual_settings": "🎨 إعدادات العرض",
        "layer_opacity": "شفافية الطبقة",
        "generate_map": "إنشاء الخريطة",
        "error_asset": "خطأ في معالجة الأصول",
        "interactive_map": "الخريطة التفاعلية",
        "no_data_month": "لا توجد بيانات للشهر والمعامل المحددين",
        "statistics": "الإحصاءات",
        "time_series_analysis": "تحليل السلاسل الزمنية",
        "click_map": "📌 انقر على الخريطة لعرض بيانات السلاسل الزمنية لذلك الموقع",
        "error_map": "خطأ في إنشاء الخريطة",
        "welcome_title": "مرحباً بكم في لوحة تحليل المياه الجوفية",
        "welcome_text": "اختر المعاملات وانقر على 'إنشاء الخريطة' لبدء التحليل",
        "about_tool": "ℹ️ حول هذه الأداة",
        "about_text": """توفر هذه اللوحة إمكانيات شاملة لتحليل المياه الجوفية:

- 🌍 **التصور التفاعلي**: عرض بيانات المياه الجوفية الشهرية على خريطة تفاعلية
- 📊 **التحليل الإحصائي**: الوصول إلى الإحصاءات الرئيسية للمعامل المحدد
- 📈 **تحليل السلاسل الزمنية**: انقر على أي موقع لعرض الاتجاهات التاريخية
- 📥 **تصدير البيانات**: تنزيل السلاسل الزمنية والملخصات الإقليمية بصيغة CSV
- 🎨 **عرض قابل للتخصيص**: ضبط معاملات التصور حسب احتياجاتك

مصادر البيانات: FAO WaPOR v3 (التبخر-نتح الفعلي)، CHIRPS (الأمطار)،
OpenLandMap (خصائص التربة)، تمت المعالجة في Google Earth Engine.

للدعم أو مزيد من المعلومات، يرجى الاتصال بفريق التطوير.""",
        "layer_statistics": "إحصاءات الطبقة",
        "minimum": "الحد الأدنى",
        "maximum": "الحد الأقصى",
        "mean": "المتوسط",
        "error_statistics": "خطأ في حساب الإحصاءات",
        "no_data_location": "لا توجد بيانات لهذا الموقع",
        "date": "التاريخ",
        "time_series_title": "السلسلة الزمنية لـ {parameter} عند ({lat}, {lon})",
        "legend": "مفتاح {parameter}",
        "layer": "طبقة",
        "abstraction_mm": "السحب (مم)",
        "abstraction_m3": "السحب (م³)",
        "recharge_mm": "التغذية الجوفية (مم)",
        "recharge_m3": "التغذية الجوفية (م³)",
        "error_get_assets": "خطأ في جلب الأصول",
        "error_parse_date": "خطأ في تحليل التاريخ من الأصل",
        "value_label": "القيمة",
        "download_csv": "📥 تنزيل بصيغة CSV",
        "regional_summary": "الملخص الشهري الإقليمي",
        "compute_summary": "حساب الملخص الإقليمي",
        "summary_help": "متوسط القيمة على كامل منطقة الدراسة لكل شهر (قد يستغرق دقيقة)",
        "summary_title": "المتوسط الإقليمي لـ {parameter} شهرياً",
        "computing": "جارٍ الحساب... قد يستغرق دقيقة",
        "raw_data": "عرض البيانات الخام",
        "nav_abstraction_mm": "السحب (مم)",
        "nav_abstraction_m3": "السحب (م³)",
        "nav_recharge_mm": "التغذية الجوفية (مم)",
        "nav_recharge_m3": "التغذية الجوفية (م³)",
        "nav_region": "المنطقة",
        "nav_subnational": "دون الوطني",
        "nav_national": "وطني",
        "nav_analysis": "التحليل",
        "nav_wsi": "مؤشر الإجهاد المائي",
        "nav_water_balance": "التوازن المائي",
        "nav_climate_et": "المناخ / التبخر-النتح",
        "nav_irrigation": "كفاءة الري",
        "nav_aeti": "التبخر-النتح الفعلي (AETI)",
        "nav_pet": "التبخر-النتح المحتمل (PET)",
        "nav_precip": "هطول الأمطار",
        "nav_pwl": "فقدان المياه المحتمل (PWL)",
        "nav_download": "تنزيل",
        "btn_reset": "🔄 إعادة تعيين",
        "info_btn": "ℹ️ معلومات",
        "data_status": "حالة البيانات",
        "active_months": "الأشهر النشطة",
        "last_update": "آخر تحديث",
        "select_date": "اختر التاريخ",
        "select_date_range": "اختر نطاق التاريخ",
        "generate_analysis": "إنشاء التحليل",
        "welcome_subtitle": "✨ مرحباً! اختر المعاملات وانقر على 'إنشاء الخريطة' لبدء التحليل.",
        "click_to_view": "انقر على الخريطة لعرض بيانات السلاسل الزمنية",
        "download_data": "📥 تنزيل البيانات",
        "download_report": "📄 تنزيل التقرير",
        "map_layer_selector": "طبقة عرض الخريطة",
        "city_erbil": "أربيل - شمامك",
        "city_duhok": "دهوك",
        "city_hawler": "هولير - أربيل",
        "city_sulaimaniy": "السليمانية",
        "city_halabja": "حلبجة",
        "about_video": "Rain to Groundwater - Arabic.mp4",
        "donate_tool": "💝 تبرع",
        "donate_text": """مساهمتكم الكريمة ضرورية لتطوير هذه اللوحة وتحليل المياه الجوفية والسطحية والسدود في إقليم كردستان. بدعمكم، تساهمون في ترسيخ هذه الأداة كأداة أساسية لمراقبة المياه — باعتبار الإقليم ركيزة أساسية في منظومة المياه العراقية.

كل تبرع، مهما كان حجمه، يصنع فرقاً حقيقياً نحو إدارة مستدامة للمياه واتخاذ قرارات مبنية على المعرفة. شكراً لكم على مساهمتكم في إحداث التغيير.""",
        "contact_tool": "📞 اتصل بنا",
        "contact_text": """**📧 البريد الإلكتروني:**  
[amer.khudhur1@gmail.com](mailto:amer.khudhur1@gmail.com)

**📍 العنوان:**  
العراق — أربيل

**📱 الجوال:**  
+964 750 406 5024

**💬 واتساب:**  
+964 750 406 5024

**🔗 لينكدإن:**  
[linkedin.com/in/amer-khudhur](https://www.linkedin.com/in/amer-khudhur)""",
        "related_resources": "🔗 الموارد ذات الصلة",
                "specify_location": "📍 تحديد الموقع",
        "select_coord_system": "اختر نظام الإحداثيات",
        "wgs84_degrees": "WGS84 (درجات عشرية)",
        "utm_meters": "UTM (أمتار)",
        "mgrs_grid": "MGRS (الشبكة العسكرية)",
        "latitude": "خط العرض",
        "longitude": "خط الطول",
        "utm_zone": "منطقة UTM (1-60)",
        "hemisphere": "نصف الكرة",
        "easting": "الشرق (متر)",
        "northing": "الشمال (متر)",
        "mgrs_string": "نص MGRS (مثال: 38SMB4130004000)",
        "ok_btn": "✅ موافق",
        "cancel_btn": "❌ إلغاء",
        "parsed_wgs84": "WGS84 المحولة:",
        "invalid_utm": "إحداثيات UTM غير صالحة:",
        "invalid_mgrs": "نص MGRS غير صالح. يرجى التأكد من تضمين المنطقة والنطاق ومربع الشبكة وعدد زوجي من الأرقام (مثال: 38SMB4130004000).",
        "could_not_convert": "تعذر تحويل الإحداثيات. يرجى التحقق من المدخلات.",
        "me_tool": "📊 الرصد والتقييم للموارد المائية",
        "me_text": """**الرصد والتقييم — الموارد المائية**

**الرصد** يتابع البيانات الروتينية (مناسيب المياه، السحب، الخزن، الفعالية، الإنفاق).
**التقييم** يقيّم دورياً النتائج والعدالة والاستدامة.

- 🏞️ **المياه الجوفية** — السحب مقابل التغذية، خزن الخزان الجوفي، جودة المياه
- 🌊 **المياه السطحية** — تصريف الأنهار، مناسيب الخزانات، توزيع المياه، الجودة
- 🏗️ **السدود** — الخزن، السلامة الإنشائية، الفعالية، التوضع الرسوبي

**قضايا شاملة:** عدالة الوصول · الاستدامة عبر الزمن · الأداء المالي والتشغيلي

*تواصل مع الفريق للمساهمة ببيانات الرصد والتقييم أو مراجعة الإطار الكامل.*""",
        "tab_groundwater": "المياه الجوفية",
        "tab_surface_water": "المياه السطحية",
        "tab_dams": "السدود",
    },
    "ku": {
        "page_title": "شیکردنەوەی ئاوی ژێرزەوی",
        "dashboard_header": "شیکردنەوەی ئاوی ژێرزەوی — هەرێمی هەولێر",
        "country": "وڵات / ناوچە",
        "ee_init_failed": "دەستپێکردنی ئێرث ئینجین شکستی هێنا. تکایە ڕەقمەکانی خۆت بپشکنە.",
        "ee_init_critical": "هەڵەی گەورە لە دەستپێکردنی ئێرث ئینجین",
        "ee_init_default": "ئێرث ئینجین بە ڕەقمی بنەڕەتی دەستپێکرا",
        "ee_verify_failed": "پشکنینی ئێرث ئینجین شکستی هێنا",
        "ee_init_error": "دەستپێکردنی ئێرث ئینجین شکستی هێنا",
        "control_panel": "پانێلی کۆنتڕۆڵ",
        "location_settings": "📍 ڕێکخستنەکانی شوێن",
        "latitude": "پانی",
        "longitude": "درێژی",
        "zoom_level": "ئاستی زووم",
        "data_selection": "هەڵبژاردنی داتا",
        "parameter": "پارامەتر",
        "parameter_help": "پارامەتری خواست بۆ بینین هەڵبژێرە",
        "no_assets": "هیچ ئەستێک نەدۆزرایەوە لە ڕێڕەوی دیاریکراو. تکایە ڕێڕەوەکە و مۆڵەتەکان بپشکنە.",
        "no_dates": "هیچ بەروارێکی دروست نەدۆزرایەوە لە ئەستەکاندا",
        "month": "مانگ",
        "visual_settings": "🎨 ڕێکخستنەکانی بینین",
        "layer_opacity": "ڕوونی چین",
        "generate_map": "دروستکردنی نەخشە",
        "error_asset": "هەڵە لە بەرکارهێنانی ئەست",
        "interactive_map": "نەخشەی کارلێک",
        "no_data_month": "هیچ داتایەک بۆ مانگ و پارامەتری دیاریکراو بوونی نییە",
        "statistics": "ئامارەکان",
        "time_series_analysis": "شیکردنەوەی زنجیرەکاتی",
        "click_map": "📌 کلیک لەسەر نەخشەکە بکە بۆ بینینی داتای زنجیرەکاتی بۆ ئەو شوێنە",
        "error_map": "هەڵە لە دروستکردنی نەخشە",
        "welcome_title": "بەخێربێیت بۆ پانێلی شیکردنەوەی ئاوی ژێرزەوی",
        "welcome_text": "پارامەترەکان هەڵبژێرە و کلیک لە 'دروستکردنی نەخشە' بکە بۆ دەستپێکردنی شیکردنەوەکەت",
        "about_tool": "ℹ️ دەربارەی ئەم ئامرازە",
        "about_text": """ئەم پانێلە توانای شیکردنەوەی گشتگیری ئاوی ژێرزەوی دابین دەکات:

- 🌍 **بینینی کارلێک**: داتای ئاوی ژێرزەوی مانگانە لەسەر نەخشەی کارلێک ببینە
- 📊 **شیکردنەوەی ئاماری**: دەستگەیشتن بە ئامارە سەرەکییەکان بۆ پارامەتری دیاریکراو
- 📈 **شیکردنەوەی زنجیرەکاتی**: کلیک لەسەر هەر شوێنێک بکە بۆ بینینی ڕەوتە مێژووییەکان
- 📥 **هەناردنی داتا**: دابەزاندنی زنجیرەکات و پوختەی ناوچەیی وەک CSV
- 🎨 **پیشاندانی گونجاو**: ڕێکخستنی پارامەترەکانی بینین بەپێی پێویستییەکانی تۆ

سەرچاوەکانی داتا: FAO WaPOR v3، CHIRPS، OpenLandMap، لە Google Earth Engine دا پرسەکراوە.

بۆ پشتیوانی یان زانیاری زیاتر، تکایە پەیوەندی بە تیمی پەرەپێدانەوە بکە.""",
        "layer_statistics": "ئاماری چین",
        "minimum": "کەمترین",
        "maximum": "زۆرترین",
        "mean": "تێکڕا",
        "error_statistics": "هەڵە لە ژماردنی ئامارەکان",
        "no_data_location": "هیچ داتایەک بۆ ئەم شوێنە بوونی نییە",
        "date": "بەروار",
        "time_series_title": "زنجیرەکات بۆ {parameter} لە ({lat}, {lon})",
        "legend": "ڕێنوێنی {parameter}",
        "layer": "چین",
        "abstraction_mm": "دەرهێنان (مم)",
        "abstraction_m3": "دەرهێنان (م³)",
        "recharge_mm": "پڕبوونەوە (مم)",
        "recharge_m3": "پڕبوونەوە (م³)",
        "error_get_assets": "هەڵە لە هێنانی ئەستەکان",
        "error_parse_date": "هەڵە لە شیکردنەوەی بەروار لە ئەست",
        "value_label": "نرخ",
        "download_csv": "📥 دابەزاندن وەک CSV",
        "regional_summary": "پوختەی مانگانەی ناوچەیی",
        "compute_summary": "ژماردنی پوختەی ناوچەیی",
        "summary_help": "تێکڕای نرخ بۆ هەموو ناوچەی لێکۆڵینەوە بۆ هەر مانگێک (لەوانەیە خولەکێک بخایەنێت)",
        "summary_title": "تێکڕای ناوچەیی {parameter} بۆ هەر مانگێک",
        "computing": "تێژینەوە... لەوانەیە خولەکێک بخایەنێت",
        "raw_data": "داتای خاو",
        "nav_abstraction_mm": "دەرهێنان (مم)",
        "nav_abstraction_m3": "دەرهێنان (م³)",
        "nav_recharge_mm": "پڕبوونەوە (مم)",
        "nav_recharge_m3": "پڕبوونەوە (م³)",
        "nav_region": "ناوچە",
        "nav_subnational": "ناوچەیی",
        "nav_national": "نیشتمانی",
        "nav_analysis": "شیکردنەوە",
        "nav_wsi": "پێوەرەی کێشەی ئاو",
        "nav_water_balance": "هاوسەنگی ئاو",
        "nav_climate_et": "کەشوهەوا / هەڵمبوون",
        "nav_irrigation": "کاریگەری ئاودێری",
        "nav_aeti": "هەڵمبوونی ڕاستەقینە (AETI)",
        "nav_pet": "هەڵمبوونی پێشبینیکراو (PET)",
        "nav_precip": "بارانبارین",
        "nav_pwl": "لەدەستدانی ئاوی پێشبینیکراو (PWL)",
        "nav_download": "دابەزاندن",
        "btn_reset": "🔄 ڕیسێت",
        "info_btn": "ℹ️ زانیاری",
        "data_status": "دۆخی داتا",
        "active_months": "مانگە چالاکەکان",
        "last_update": "دوایین نوێکردنەوە",
        "select_date": "بەروار هەڵبژێرە",
        "select_date_range": "بەرواری دەستپێک و کۆتایی هەڵبژێرە",
        "generate_analysis": "دروستکردنی شیکردنەوە",
        "welcome_subtitle": "✨ بەخێربێیت! پارامەترەکان هەڵبژێرە و کلیک لە 'دروستکردنی نەخشە' بکە بۆ دەستپێکردنی شیکردنەوەکەت.",
        "click_to_view": "کلیک لەسەر نەخشەکە بکە بۆ بینینی داتای زنجیرەکاتی",
        "download_data": "📥 دابەزاندنی داتا",
        "download_report": "📄 دابەزاندنی ڕاپۆرت",
        "map_layer_selector": "چینی پیشاندانی نەخشە",
        "city_erbil": "هەولێر - شمامک",
        "city_duhok": "دهۆک",
        "city_hawler": "هەولێر",
        "city_sulaimaniy": "سلێمانی",
        "city_halabja": "هەلەبجە",
        "about_video": "Rain to Groundwater - Kurdish.mp4",
        "donate_tool": "💝 بەخشین",
        "donate_text": """بەشدارییە بەخشندەکەتان زۆر گرنگە بۆ پەرەپێدانی ئەم پانێلەیە بۆ شیکردنەوەی ئاوی ژێرزەوی، ئاوی سەرزەوی و بەنداوەکان لە هەرێمی کوردستان. بە پشتگیریکردن، یارمەتی دەدەن ئەم ئامرازە وەک ئامرازییەکی سەرەکی بۆ چاودێری ئاو جێگیر ببێت — بەو پێیەی هەرێمەکە بەشێکی سەرەکی سیستەمی ئاوی عێراقە.

هەر بەخشینێک، چەندەیش بچووک بێت، گۆڕانکارییەکی ڕاستەقینە دروست دەکات بەرەو بەڕێوەبردنی بەردەوامی ئاو و بڕیاردانی ئاگادارانە. سوپاس بۆ بەشداریکردنتان لە دروستکردنی گۆڕانکاری.""",
        "contact_tool": "📞 پەیوەندی بکە",
        "contact_text": """**📧 ئیمەیل:**  
[amer.khudhur1@gmail.com](mailto:amer.khudhur1@gmail.com)

**📍 ناونیشان:**  
عێراق — هەولێر

**📱 مۆبایل:**  
+964 750 406 5024

**💬 واتساپ:**  
+964 750 406 5024

**🔗 لینکدئین:**  
[linkedin.com/in/amer-khudhur](https://www.linkedin.com/in/amer-khudhur)""",
        "related_resources": "🔗 سەرچاوە پەیوەندیدارەکان",
                "specify_location": "📍 دیاریکردنی شوێن",
        "select_coord_system": "سیستەمی کۆئۆردینات هەڵبژێرە",
        "wgs84_degrees": "WGS84 (پلەی دەیی)",
        "utm_meters": "UTM (مەتر)",
        "mgrs_grid": "MGRS (تۆڕی سەربازی)",
        "latitude": "پانی",
        "longitude": "درێژی",
        "utm_zone": "ناوچەی UTM (1-60)",
        "hemisphere": "نیوەگۆی زەوی",
        "easting": "ڕۆژهەڵات (مەتر)",
        "northing": "باکوور (مەتر)",
        "mgrs_string": "دەقی MGRS (بۆ نموونە: 38SMB4130004000)",
        "ok_btn": "✅ باشە",
        "cancel_btn": "❌ پاشگەزبوونەوە",
        "parsed_wgs84": "WGS84 گۆڕدراو:",
        "invalid_utm": "کۆئۆردیناتەکانی UTM نادروستن:",
        "invalid_mgrs": "دەقی MGRS نادروستە. تکایە دڵنیابەرەوە کە ناوچە و پشت و چوارگۆشەی تۆڕ و ژمارەی جووت لەخۆدەگرێت (بۆ نموونە: 38SMB4130004000).",
        "could_not_convert": "نەتوانرا کۆئۆردیناتەکان بگۆڕدرێن. تکایە پشکنینی خانەکان بکە.",
        "me_tool": "📊 چاودێری و هەڵسەنگاندنی سەرچاوەکانی ئاو",
        "me_text": """**چاودێری و هەڵسەنگاندن — سەرچاوەکانی ئاو**

**چاودێری** داتای ڕۆتینی دەپشکنێت (ئاستی ئاو، دەرهێنان، خەزن، کارایی، خەرجی).
**هەڵسەنگاندن** بە شێوەیەکی خولاوە ئەنجام، دادپەروەری و بەردەوامی هەڵدەسەنگێنێت.

- 🏞️ **ئاوی ژێرزەوی** — دەرهێنان بەرامبەر پڕبوونەوە، خەزنی کۆئاوی، کوالێتی ئاو
- 🌊 **ئاوی سەرزەوی** — ڕژانی ڕووبار، ئاستی بەنداو، دابەشکردنی ئاو، کوالێتی
- 🏗️ **بەنداوەکان** — خەزن، سەلامەتی پێکهاتەیی، کارایی، نیشتەجێبوونی رسوب

**هێڵە گشتییەکان:** دادپەروەری دەستگەیشتن · بەردەوامی بەدرێژایی کات · کارایی دارایی و کارگێڕی

*پەیوەندی بە تیمەکەوە بکە بۆ بەشداریکردن لە داتای چاودێری و هەڵسەنگاندن یان پێداچوونەوەی چوارچێوەی تەواو.*""",
        "tab_groundwater": "ئاوی ژێرزەوی",
        "tab_surface_water": "ئاوی سەرزەوی",
        "tab_dams": "بەنداوەکان",
    },
}


def t(key, **kwargs):
    """Get translated string for the current language"""
    lang = st.session_state.get("lang", "en")
    text = TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text


# ==================== Country configuration ====================
APP_DIR = Path(__file__).parent
CONFIG_DIR = APP_DIR / "config"

# REMOVED @st.cache_data HERE
def load_country_configs():
    """Load all country config files."""
    configs = {}
    search_dirs = [CONFIG_DIR, APP_DIR] if CONFIG_DIR.is_dir() else [APP_DIR]
    for folder in search_dirs:
        for f in sorted(folder.glob("*.json")):
            try:
                cfg = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                st.error(f"Failed to read {f.name}: {e}") # <--- ADDED THIS TO SEE ERRORS
                continue
            if isinstance(cfg, dict) and "key" in cfg and "asset_path" in cfg:
                configs.setdefault(cfg["key"], cfg)
        if configs:
            break
    return configs


def country_label(cfg):
    name = cfg["name_ar"] if st.session_state.get("lang") == "ar" else cfg["name_en"]
    return f"{cfg.get('flag', '')} {name}".strip()


# ==================== Earth Engine ====================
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


# ==================== Map helpers ====================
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
        border-radius: 0px !important; /* REMOVES ROUNDED CORNERS */
        box-shadow: none !important;
    }

    /* HIDES THE LEAFLET / OSM TEXT */
    .leaflet-control-attribution {
        display: none !important;
    }
    .leaflet-bottom.leaflet-right {
        display: none !important;
    }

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
    # Just use the translation for the title, no units attached!
    title = t(parameter)
    
    palette = vis_params["palette"]
    vmin = vis_params["min"]
    vmax = vis_params["max"]
    n = len(palette)
    stops = ", ".join(
        f"{color} {int(i * 100 / (n - 1))}%"
        for i, color in enumerate(palette)
    )
    num_ticks = 5
    tick_values = [vmin + (vmax - vmin) * i / (num_ticks - 1) for i in range(num_ticks)]
    tick_labels = "".join(
        f'<span style="flex:1; text-align:center;">{v:,.0f}</span>'
        for v in tick_values
    )
    # Build the color gradient vertically (bottom to top)
    vertical_stops = ", ".join(
        f"{color} {int(i * 100 / (n - 1))}%"
        for i, color in enumerate(reversed(palette))
    )

    # Build tick labels vertically (top to bottom)
    tick_labels = "".join(
        f'<div style="margin: 4px 0;">{v:,.0f}</div>'
        for v in reversed(tick_values)
    )

    legend_html = f"""
    <div style="
        position: absolute;
        top: 50%; 
        right: 10px; /* <--- MOVED CLOSER TO THE RIGHT EDGE (from 60px to 10px) */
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
        gap: 8px; /* Slightly tighter gap */
    ">
        <!-- 1. The Title (Rotated) -->
        <div style="
            color: #000000; 
            font-weight: 700;
            font-size: 18px; 
            writing-mode: vertical-rl; 
            transform: rotate(180deg); 
            text-align: center;
        ">{title}</div>

        <!-- 2. The vertical color bar - THINNER (12px) -->
        <div style="
            height: 280px; 
            width: 12px; /* <--- THINNER (was 22px) */
            border-radius: 3px;
            border: 1px solid rgba(0, 0, 0, 0.5); 
            background: linear-gradient(to top, {vertical_stops}); 
        "></div>
        
        <!-- 3. The vertical labels -->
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


# ==================== Analysis ====================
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


@st.cache_data(ttl=3600)
def get_time_series_data(point, parameter, assets):
    """Monthly values of `parameter` at a clicked point. point = [lat, lon]"""
    ee_geom = ee.Geometry.Point([point[1], point[0]])
    return _time_series_for_geometry(ee_geom, parameter, assets, scale=30)


def create_empty_time_series_plot(parameter, lat, lon):
    """Create an empty time series plot with a message to click on the map"""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],
            mode="lines+markers",
            line=dict(color="#000000", width=3.5),
            marker=dict(size=8, color="#000000"),
        )
    )
    fig.add_annotation(
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        text=t("click_to_view"),
        showarrow=False,
        font=dict(size=16, color="#ffffff"),
        align="center",
    )
    fig.update_layout(
        title=dict(
            text=t("time_series_title", parameter=t(parameter), lat=f"{lat:.4f}", lon=f"{lon:.4f}"),
            font=dict(color="#ffffff"),
            y=0.92,          # <--- MOVED TITLE DOWN
            x=0.02,          # <--- LEFT ALIGNED
            xanchor="left"   # <--- LEFT ALIGNED
        ),
        xaxis=dict(
            title=dict(text=t("date"), font=dict(color="#ffffff")),
            tickmode="array",
            tickvals=[],
            ticktext=[],
            tickangle=45,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff"),
        ),
        yaxis=dict(
            title=dict(text=t(parameter), font=dict(color="#ffffff")),
            showgrid=True,
            zeroline=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff"),
        ),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        height=350,
        margin=dict(t=50, b=80, l=50, r=50),
    )
    return fig


def create_time_series_plot(time_series_data, parameter, lat, lon, csv_data=None, filename=None):
    """Create time series plot with optional download button as annotation"""
    import base64
    df = pd.DataFrame(time_series_data)
    if df.empty:
        return create_empty_time_series_plot(parameter, lat, lon)
    df = df.sort_values("date")
    months = [d.strftime("%Y-%m") for d in df["date"]]
    x_numeric = list(range(len(months)))
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_numeric,
            y=df["value"].tolist(),
            mode="lines+markers",
            line=dict(color="#000000", width=3.5),
            marker=dict(size=8, color="#000000"),
            hovertemplate="%{text}: %{y:.2f}<extra></extra>",
            text=months,
        )
    )

    fig.update_layout(
        title=dict(
            text=t("time_series_title", parameter=t(parameter), lat=f"{lat:.4f}", lon=f"{lon:.4f}"),
            font=dict(color="#ffffff"),
            y=0.92,          # <--- MOVED TITLE DOWN
            x=0.02,          # <--- LEFT ALIGNED
            xanchor="left"   # <--- LEFT ALIGNED
        ),
        xaxis=dict(
            title=dict(text=t("date"), font=dict(color="#ffffff")),
            tickmode="array",
            tickvals=x_numeric,
            ticktext=months,
            tickangle=45,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff", weight="bold"),
        ),
        yaxis=dict(
            title=dict(text=t(parameter), font=dict(color="#ffffff")),
            showgrid=True,
            zeroline=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff", weight="bold"),
        ),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        height=350,
        margin=dict(t=50, b=80, l=50, r=50),
    )
    return fig


def to_csv_bytes(rows, value_col="value"):
    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = df["date"].dt.strftime("%Y-%m")
    return df.to_csv(index=False).encode("utf-8")


def create_regional_summary_plot(summary_data, parameter, csv_data=None, filename=None, button_text="📥 Download as CSV"):
    """Create a dual-axis bar chart with a moving average trend line."""
    df = pd.DataFrame(summary_data)
    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            title=t("no_data_location"),
            xaxis_title=t("date"),
            yaxis_title=t(parameter),
            height=300,
        )
        return fig

    df = df.sort_values("date")
    months_lbl = [d.strftime("%Y-%m") for d in df["date"]]
    df["trend"] = df["mean"].rolling(window=12, min_periods=1).mean()

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=months_lbl,
            y=df["mean"],
            name=t(parameter),
            marker=dict(
                color="#cbff49",
                line=dict(width=0)
            ),
            opacity=0.9,
        )
    )

    fig.add_trace(
        go.Scatter(
            x=months_lbl,
            y=df["trend"],
            name="12-Month Trend",
            mode="lines",
            line=dict(color="#000000", width=3.5),
            yaxis="y2"
        )
    )

    fig.update_layout(
        title=None,
        template="plotly_white",
        height=350,
        margin=dict(t=80, b=60, l=60, r=60),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        yaxis=dict(
            title=dict(text=f"Mean {t(parameter)}", font=dict(weight="bold", color="#ffffff")),
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            zeroline=False,
            tickfont=dict(weight="bold", color="#ffffff")
        ),
        yaxis2=dict(
            title=dict(text="Trend", font=dict(weight="bold", color="#ffffff")),
            overlaying="y",
            side="right",
            showgrid=False,
            zeroline=False,
            tickfont=dict(weight="bold", color="#ffffff")
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.05,
            xanchor="center",
            x=0.5,
            font=dict(color="#ffffff", weight="bold"),
            bgcolor="rgba(0,0,0,0)"
        ),
        xaxis=dict(
            tickangle=45,
            showgrid=False,
            tickfont=dict(weight="bold", color="#ffffff")
        )
    )
    return fig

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

    # ---- DARK THEME CSS ----
    css_content = """
        <style>
        .stApp > header button { display: none !important; }
        header button { display: none !important; }
        header div:has(button) { display: none !important; }
        header [data-testid="stHeader"] [data-testid="stToolbar"] { display: none !important; }
        .st-emotion-cache-1h9usn1 { display: none !important; }
        .stApp > header {
            background: transparent !important;
            box-shadow: none !important;
            height: 0px !important;
            min-height: 0px !important;
            padding: 0px !important;
        }
        .stApp { margin-top: 0 !important; }
        #.stApp { background-color: #0e1117 !important; }
        #.main .block-container { padding-top: 0rem !important; padding-bottom: 1rem !important; }
        #div[data-testid="stVerticalBlock"] { background-color: #0e1117 !important; }

        .stApp { background-color: #FFFFFF !important; } /* White */
        .main .block-container { padding-top: 0rem !important; padding-bottom: 1rem !important; }
        div[data-testid="stVerticalBlock"] { background-color: #FFFFFF !important; }

        /* COSMIC BLOOM BANNER */
        .banner {
            background: linear-gradient(135deg, #0d41e1 0%, #07c8f9 100%) !important; /* Forced Blue Gradient */
            padding: 1rem 3rem 1rem 3rem;
            margin: 0 !important;
            color: #ffffff !important; /* Force white text */
            text-shadow: 0 2px 4px rgba(0,0,0,0.4);
            box-shadow: 0 4px 30px rgba(13, 65, 225, 0.3); 
            position: relative;
            overflow: hidden;
            width: 100% !important;
            border-radius: 0;
            display: block;
        }
        
        /* Ensure the title inside the banner is white */
        .banner-title h1 {
            color: #ffffff !important;
        }
        
        /* Ensure the subtitle is also white */
        .banner-title .subtitle {
            color: rgba(255, 255, 255, 0.9) !important;
        }
        .banner::before {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: radial-gradient(circle at 15% 25%, rgba(180, 41, 249, 0.12) 0%, transparent 40%), radial-gradient(circle at 85% 75%, rgba(255, 107, 157, 0.08) 0%, transparent 35%), radial-gradient(circle at 45% 50%, rgba(38, 197, 243, 0.06) 0%, transparent 50%);
            pointer-events: none;
        }
        .banner-inner {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            flex-wrap: wrap;
            gap: 2rem;
            position: relative;
            z-index: 1;
            margin-left: 20px;
        }
        .banner-title { flex: 1; min-width: 200px; text-align: left; }
        .banner-title h1 { font-size: 2rem; font-weight: 700; margin: 0; padding: 0; color: white; text-shadow: 0 2px 20px rgba(180, 41, 249, 0.5); text-align: left; }
        .banner-title .subtitle { font-size: 0.95rem; color: rgba(255,255,255,0.85); margin: 0.25rem 0 0 0; padding: 0; text-align: left; }
        .banner-title .welcome {
            font-size: 0.95rem;
            font-weight: 600;
            color: #ffffff !important;
            background: #ff5858 !important; /* Red background */
            border: 1px solid #4b749f !important; /* Red border */
            backdrop-filter: blur(10px);
            padding: 0.4rem 0.8rem;
            border-radius: 8px;
            margin: 0.6rem 0 0 0;
            display: inline-block;
            width: fit-content;
            max-width: fit-content;
            text-shadow: 0 1px 6px rgba(0, 0, 0, 0.3);
            box-shadow: 0 4px 16px rgba(255, 88, 88, 0.5); /* Red glow */
            text-align: left;
        }

        /* Text and Headers */
        h1, h2, h3, h4, h5, h6, label, .stMarkdown, .stText { color: #1a0a2e !important; } /* Dark text */
        h3 { font-size: 22px !important; }
        .click-message { font-size: 16px !important; color: #26C5F3 !important; font-weight: 400 !important; }

        /* Buttons */
        /* Buttons (Blue) */
        .stButton > button:not([kind="primary"]) {
            background-color: #0d41e1 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.5rem 1rem !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
            cursor: pointer !important;
            text-align: center !important;
            justify-content: center !important;
            align-items: center !important;
            display: flex !important;
            height: 38px !important;
            line-height: 1.2 !important;
        }
        .stButton > button:not([kind="primary"]):hover { 
            background-color: #0a32b3 !important; /* Darker blue on hover */
            color: #ffffff !important; 
            border: none !important; 
            box-shadow: 0 2px 15px rgba(13, 65, 225, 0.4) !important; 
            transform: translateY(-1px) !important; 
        }
        .stButton > button:not([kind="primary"]):active { transform: translateY(0px) !important; }
        .stButton { display: block !important; width: 100% !important; }

        /* Generate Analysis Button (Red #ff5858) */
        .stButton > button[kind="primary"] {
            background-color: #ff5858!important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.5rem 1rem !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
            cursor: pointer !important;
            text-align: center !important;
            justify-content: center !important;
            align-items: center !important;
            display: flex !important;
            height: 38px !important;
            line-height: 1.2 !important;
        }
        
        .stButton > button[kind="primary"]:hover { 
            background-color: #e64a4a !important; /* Slightly darker red on hover */
            color: white !important; 
            box-shadow: 0 2px 15px rgba(255, 88, 88, 0.5) !important; /* Red glow */
            transform: translateY(-1px) !important; 
        }
        
        .stButton > button[kind="primary"]:active { 
            transform: translateY(0px) !important; 
        }

        /* Spacing */
        .stats-section { margin-top: 0 !important; }
        .stats-section h3 { margin-top: 0 !important; padding-top: 4px !important; margin-bottom: 10px !important; }
        
        /* Pull the Time Series title UP to close the gap with the map */
        .time-series-section { 
            margin-top: -16px !important; /* <--- ADDED THIS */
        }
        .time-series-section h3 { 
            margin-top: 0 !important; /* <--- CHANGED FROM 25px TO 0 */
            margin-bottom: 10px !important; 
        }

        /* Metric Cards */
        div[data-testid="stMetric"] {
            background: #d7dce0 !important; 
            padding: 10px !important;
            border-radius: 8px !important;
            border: 1.5px solid #444444 !important; /* <--- Changed to Dark Gray to match timeline */
            margin-top: 15px !important; 
            margin-bottom: 15px !important; 
        }
        
        div[data-testid="stMetric"] label { 
            color: #0061ff !important; 
            font-weight: 700 !important; 
        }
        
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] { 
            color: #1a0a2e !important; 
        }
        
        /* Change the label color to Blue #0061ff */
        div[data-testid="stMetric"] label { 
            color: #0061ff !important; 
            font-weight: 700 !important; /* Optional: make it bold for better visibility */
        }
        
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] { 
            color: #1a0a2e !important; /* Keep the numbers dark */
        }

        

        #/* Alerts & Expanders */
        #.stAlert { background: linear-gradient(135deg, #1a0a2e, #2d1b4e) !important; color: #e0e0e0 !important; }
        #.streamlit-expanderHeader { background: linear-gradient(135deg, #1a0a2e, #2d1b4e) !important; color: #e0e0e0 !important; }
        #.streamlit-expanderContent { background: linear-gradient(135deg, #1a0a2e, #2d1b4e) !important; color: #e0e0e0 !important; }

        /* Alerts & Expanders */
        .stAlert { background: #f0f2f6 !important; color: #1a0a2e !important; }
        .streamlit-expanderHeader { background: #f8f9fa !important; color: #1a0a2e !important; }
        .streamlit-expanderContent { background: #FFFFFF !important; color: #1a0a2e !important; }

        /* Map and Iframes */
        .leaflet-control-attribution, .folium-map .leaflet-control-attribution { display: none !important; }
        .stDataFrame { background-color: #1a0a2e !important; }
        .stSidebar { background-color: #0e1117 !important; }
        
        /* Divider Lines */
        hr {
            border: none !important;
            height: 2px !important; 
            background-color: #0061ff !important; 
            margin-top: 0px !important; /* <--- REDUCED FROM 20px TO 5px */
            margin-bottom: 30px !important; /* Keeps space below */
            border-radius: 2px !important; 
            box-shadow: 0 0 10px rgba(0, 97, 255, 0.4) !important; 
        }

        /* Parameters */
        div[class*="st-key-param_mm_active"] .stButton > button:not([kind="primary"]),
        div[class*="st-key-param_m3_active"] .stButton > button:not([kind="primary"]),
        div[class*="st-key-param__active"] .stButton > button:not([kind="primary"]) {
            background-color: #ffffff !important;
            color: #1a0a2e !important;
            border: 2px solid #696eff !important;
            box-shadow: 0 2px 12px rgba(255, 255, 255, 0.3) !important;
        }
        div[class*="st-key-param_mm_active"] .stButton > button:not([kind="primary"]):hover,
        div[class*="st-key-param_m3_active"] .stButton > button:not([kind="primary"]):hover,
        div[class*="st-key-param__active"] .stButton > button:not([kind="primary"]):hover {
            background-color: #f0f0f0 !important;
            color: #1a0a2e !important;
        }
        div[class*="st-key-param_mm_inactive"] .stButton > button:not([kind="primary"]),
        div[class*="st-key-param_m3_inactive"] .stButton > button:not([kind="primary"]),
        div[class*="st-key-param__inactive"] .stButton > button:not([kind="primary"]) {
            background-color: #a8f368 !important;
            color: #1a0a2e !important;
        }
        div[class*="st-key-param_mm_inactive"] .stButton > button:not([kind="primary"]):hover,
        div[class*="st-key-param_m3_inactive"] .stButton > button:not([kind="primary"]):hover,
        div[class*="st-key-param__inactive"] .stButton > button:not([kind="primary"]):hover {
            background-color: #8fd154 !important;
            color: #1a0a2e !important;
        }
        
        /* Header Border */
        div[data-testid="stMarkdownContainer"]:has(h3:contains("Interactive Map")) {
            border: 8px solid #e81cff !important;
            border-radius: 12px !important;
            padding: 8px 18px !important;
            display: inline-block !important;
            background: rgba(232, 28, 255, 0.12) !important;
            box-shadow: 0 0 20px rgba(232, 28, 255, 0.4) !important;
        }

        /* Force Map container to have NO rounded corners and NO border */
        div[data-testid="stIFrame"] {
            border: none !important;
            border-radius: 0px !important; /* REMOVES ROUNDED CORNERS */
            overflow: hidden !important;
            box-shadow: none !important;
            padding: 0 !important;
        }

        /* ===== Specify Location button — Dark Purple Theme ===== */
        div[class*="st-key-open_specify_location"] button,
        div[class*="st-key-open_specify_location"] .stButton > button,
        html body div[class*="st-key-open_specify_location"] button,
        html body div[class*="st-key-open_specify_location"] .stButton > button,
        html body button[key="open_specify_location"] {
            background-color: #1a0a2e !important;
            background: #1a0a2e !important;
            color: #ffffff !important;
            border: 1px solid #B429F9 !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            padding: 0 !important;
            min-height: 38px !important;
            height: 38px !important;
            font-size: 14px !important;
            line-height: 38px !important;
            box-shadow: none !important;
            transform: none !important;
            transition: all 0.3s ease !important;
        }

        /* Hover State */
        div[class*="st-key-open_specify_location"] button:hover,
        html body div[class*="st-key-open_specify_location"] button:hover,
        html body button[key="open_specify_location"]:hover {
            background-color: #2d1b4e !important;
            background: #2d1b4e !important;
            border-color: #e81cff !important;
            color: #ffffff !important;
            box-shadow: 0 0 10px rgba(232, 28, 255, 0.4) !important;
            transform: none !important;
        }

        /* Text color inside the button */
        div[class*="st-key-open_specify_location"] button *,
        html body div[class*="st-key-open_specify_location"] button * {
            color: #ffffff !important;
            background-color: transparent !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* Strip any inner element backgrounds Streamlit tries to apply */
        div[data-testid="stButton"] button[key="open_specify_location"] *,
        button[key="open_specify_location"] *,
        button[key="open_specify_location"]:hover * {
            color: #ffffff !important;
            background-color: transparent !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* ===== Location Form (Matching the Date Form Design) ===== */
        div[class*="st-key-location_form_wrap"] {
            background-color: #ffffff !important;
            border: 1px solid #c6c5c1 !important;
            border-radius: 12px !important;
            padding: 20px 24px !important;
            width: 100% !important;
            max-width: 520px !important; 
            margin-top: 1px !important;
            margin-bottom: 1px !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2) !important;
        }

        /* Text styling (Dark purple text on white background) */
        div[class*="st-key-location_form_wrap"] h3,
        div[class*="st-key-location_form_wrap"] h4,
        div[class*="st-key-location_form_wrap"] label,
        div[class*="st-key-location_form_wrap"] p,
        div[class*="st-key-location_form_wrap"] .stMarkdown,
        div[class*="st-key-location_form_wrap"] .stCaption {
            color: #1a0a2e !important;
        }
        
        div[class*="st-key-location_form_wrap"] h3 {
            font-size: 16px !important; 
            margin-bottom: 5px !important;
            margin-top: 0px !important;
            color: #1a0a2e !important;
        }

        /* Number input styling */
        div[class*="st-key-location_form_wrap"] input[type="number"] {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 1px solid #c6c5c1 !important;
        }
        div[class*="st-key-location_form_wrap"] div[data-baseweb="input"] {
            background-color: #ffffff !important;
        }

        /* Cancel Button (Light gray with red X) */
        div[class*="st-key-location_form_wrap"] button:not([kind="primary"]) {
            background-color: #ffffff !important;
            color: #1a0a2e !important;
            border: 1px solid #c6c5c1 !important;
            border-radius: 6px !important;
            font-size: 14px !important;
            height: 38px !important;
            min-height: 38px !important;
        }
        div[class*="st-key-location_form_wrap"] button:not([kind="primary"]):hover {
            background-color: #f0f2f6 !important;
        }

        /* OK Button (Cyan #60efff) */
        div[class*="st-key-location_form_wrap"] button[kind="primary"] {
            background-color: #60efff !important; 
            color: #1a0a2e !important; 
            border: none !important;
            border-radius: 6px !important;
            font-size: 14px !important;
            height: 38px !important;
            min-height: 38px !important;
            font-weight: 700 !important;
        }
        
        div[class*="st-key-location_form_wrap"] button[kind="primary"]:hover {
            background-color: #4cd6e6 !important; /* Slightly darker cyan on hover */
        }

        /* Stats & Metrics */
        div[class*="st-key-stats_metrics_row"] { margin-top: -50px !important; padding-top: 0 !important; }
        div[data-testid="column"]:has(div[data-testid="stMetric"]) { padding-top: 0 !important; margin-top: -20px !important; }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) { padding-top: 0 !important; margin-top: -20px !important; }

        /* Date Buttons */
        div[class*="st-key-btn_start_cal_top"] button,
        div[class*="st-key-btn_end_cal_top"] button {
            background-color: #cae9ff !important;
            color: #0e1117 !important;
            border: none !important;
            border-radius: 8px !important;
            height: 38px !important;
            min-height: 38px !important;
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
        }
        div[class*="st-key-btn_start_cal_top"] button:hover,
        div[class*="st-key-btn_end_cal_top"] button:hover { background-color: #a8d8f0 !important; }

        /* Top Right Buttons */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-info_btn"]) { flex-wrap: nowrap !important; align-items: center !important; gap: 8px !important; }
        div[class*="st-key-info_btn"] button { background-color: #a8f368 !important; color: #1a0a2e !important; border-radius: 8px !important; height: 38px !important; min-height: 38px !important; width: 100% !important; padding: 0 !important; display: flex !important; justify-content: center !important; align-items: center !important; border: none !important; box-shadow: none !important; }
        div[class*="st-key-info_btn"] button:hover { background-color: #8fd154 !important; }
        div[class*="st-key-info_btn"] button * { color: #1a0a2e !important; fill: #1a0a2e !important; }
        
        /* Reset Button (Blue #0d41e1) */
        div[class*="st-key-reset_btn"] button {
            background-color: #0d41e1 !important;
            color: #ffffff !important; /* White text */
            border-radius: 8px !important;
            height: 38px !important;
            min-height: 38px !important;
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            border: none !important;
            box-shadow: none !important;
            transition: all 0.3s ease !important;
        }
        div[class*="st-key-reset_btn"] button:hover {
            background-color: #004ecc !important; /* Darker blue on hover */
            box-shadow: 0 2px 15px rgba(13, 65, 225, 0.4) !important;
        }
        div[class*="st-key-reset_btn"] button * {
            color: #ffffff !important; /* White icon and text */
            fill: #ffffff !important;
        }

        /* Language Button (Green) */
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div * {
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) input::placeholder {
            color: #1a0a2e !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div svg {
            fill: #1a0a2e !important;
            background-color: transparent !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div:hover,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div:focus,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div:active {
            background-color: #8fd154 !important; 
            border-color: #8fd154 !important;
        }

        /* Bold Fonts */
        div[class*="st-key-info_btn"] button p,
        div[class*="st-key-reset_btn"] button p,
        div[class*="st-key-btn_start_cal_top"] button p,
        div[class*="st-key-btn_end_cal_top"] button p,
        div[class*="st-key-top_generate"] button p,
        .stButton > button p { font-weight: 700 !important; font-size: 14px !important; }

        /* Hide Black X on All Selectboxes */
        div[data-testid="stSelectbox"] button[aria-label="Clear all"],
        div[data-testid="stSelectbox"] [data-baseweb="select"] button[aria-label="Clear all"],
        div[data-testid="stSelectbox"]:not(:has(input[aria-label="Region"])) [data-baseweb="select"] div[role="button"],
        div[data-testid="stSelectbox"] svg[aria-label="Clear"] { display: none !important; visibility: hidden !important; opacity: 0 !important; width: 0 !important; height: 0 !important; }
                /* ===== RESTORE BUTTON COLORS & BOLD TEXT ===== */
        
        /* 1. Abstraction (Green) */
        div[data-testid="stSelectbox"]:has(input[aria-label="Abstraction"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
            margin-top: 0px !important; 
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Abstraction"]) > div > div * {
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Abstraction"]) input::placeholder {
            color: #ffffff !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }

        /* 2. Recharge (Green) */
        div[data-testid="stSelectbox"]:has(input[aria-label="Recharge"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
            margin-top: 0px !important; 
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Recharge"]) > div > div * {
            color: #ffffff  !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Recharge"]) input::placeholder {
            color: #ffffff  !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }

        /* 3. Analysis (Green) */
        div[data-testid="stSelectbox"]:has(input[aria-label="Analysis"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
            margin-top: 0px !important; 
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Analysis"]) > div > div * {
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Analysis"]) input::placeholder {
            color: #ffffff !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }

        /* 4. Info & Download & Language (Blue #0d41e1) */
        div[data-testid="stSelectbox"]:has(input[aria-label="Info"]) > div > div,
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) > div > div,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Info"]) > div > div *,
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) > div > div *,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div * {
            color: #ffffff !important; /* White text */
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        
        div[data-testid="stSelectbox"]:has(input[aria-label="Info"]) > div > div svg,
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) > div > div svg,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div svg {
            fill: #ffffff !important;
        }

        /* Hover State */
        div[data-testid="stSelectbox"]:has(input[aria-label="Info"]) > div > div:hover,
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) > div > div:hover,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) > div > div:hover {
            background-color: #004ecc !important; 
            border-color: #004ecc !important;
        }
        
        /* ===== REGION SELECTBOX (dark blue, matching Abstraction/Recharge/Analysis) ===== */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div {
            background-color: #0d41e1 !important;
            border: 1px solid #0d41e1 !important;
            border-radius: 8px !important; 
            height: 38px !important;
            min-height: 38px !important;
            box-shadow: none !important;
            margin-top: 0px !important;
        }
        
        /* The text inside the box — white bold */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div *,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div span,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div div {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }
        
        /* The placeholder text */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) input::placeholder,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) [data-baseweb="select"] span,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) [role="combobox"] span {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }
        
        /* The dropdown arrow — white */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div svg {
            fill: #ffffff !important;
            background-color: transparent !important;
        }
        
        /* Hover — darker blue */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div:hover,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div:focus,
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) > div > div:active {
            background-color: #004ecc !important; 
            border-color: #004ecc !important;
        }
        
        /* ===== Fix Expander Text Color ===== */
        div[data-testid="stExpander"] {
            background-color: #ffffff !important;
            border: 1px solid #e0e0e0 !important;
            border-radius: 8px !important;
        }
        
        div[data-testid="stExpander"] summary {
            color: #1a0a2e !important; 
            font-weight: 700 !important; 
            text-transform: capitalize !important; 
            font-size: 15px !important; 
        }

        /* ADD THIS BLOCK TO BOLD THE INNER TEXT */
        div[data-testid="stExpander"] summary p,
        div[data-testid="stExpander"] summary span {
            font-weight: 700 !important;
            color: #1a0a2e !important;
        }
        
        div[data-testid="stExpander"] summary svg {
            color: #1a0a2e !important; 
            fill: #1a0a2e !important;
        }
        
/* ===== MAP LAYER RADIO (dark purple chips, no white square) ===== */
        div[class*="st-key-map_layer_selector"] {
            display: flex !important;
            align-items: center !important;
            gap: 8px !important;
            flex-wrap: wrap !important;
        }

        div[class*="st-key-map_layer_selector"] label {
            background-color: #1a0a2e !important;
            border: 1px solid #B429F9 !important;
            border-radius: 8px !important;
            padding: 8px 14px !important;
            height: 38px !important;
            min-height: 38px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            cursor: pointer !important;
            transition: all 0.3s ease !important;
            color: #ffffff !important;
            margin: 0 !important;
        }

        div[class*="st-key-map_layer_selector"] label * {
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            -webkit-text-fill-color: #ffffff !important;
        }

        /* Hide the radio circle (the little dot) */
        div[class*="st-key-map_layer_selector"] label > div:first-child {
            display: none !important;
        }

        /* Selected chip */
        div[class*="st-key-map_layer_selector"] label:has(input:checked) {
            background-color: #B429F9 !important;
            border-color: #e81cff !important;
            box-shadow: 0 0 10px rgba(232, 28, 255, 0.5) !important;
        }

        /* Hover */
        div[class*="st-key-map_layer_selector"] label:hover {
            border-color: #e81cff !important;
        }

        /* ===== Remove the dark box around the radio chips ===== */
        div[class*="st-key-map_layer_selector"],
        div[class*="st-key-map_layer_selector"] > div,
        div[class*="st-key-map_layer_selector"] > div > div,
        div[class*="st-key-map_layer_selector"] > div > div > div,
        div[class*="st-key-map_layer_selector"] [role="radiogroup"],
        div[class*="st-key-map_layer_selector"] [role="radiogroup"] > div,
        div[class*="st-key-map_layer_selector"] [role="radiogroup"] > div > div,
        div[data-testid="stRadio"],
        div[data-testid="stRadio"] > div,
        div[data-testid="stRadio"] > div > div {
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
        }

        /* ===== THE FIX: Hide the empty widget label (dark box) ===== */
        div[class*="st-key-map_layer_selector"] label[data-testid="stWidgetLabel"],
        div[class*="st-key-map_layer_selector"] > div > label,
        div[data-testid="stRadio"] label[data-testid="stWidgetLabel"],
        div[data-testid="stRadio"] > label,
        div[data-testid="stRadio"] [data-testid="stWidgetLabel"],
        div[data-testid="stRadioGroup"] label[data-testid="stWidgetLabel"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            min-height: 0 !important;
            max-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
            overflow: hidden !important;
            width: 0 !important;
            border: none !important;
            background: transparent !important;
        }

        /* But make sure the chip labels DO keep their dark background */
        div[class*="st-key-map_layer_selector"] label {
            background-color: #1a0a2e !important;
            border: 1px solid #B429F9 !important;
            border-radius: 8px !important;
        }

        /* ===== NUCLEAR OPTION: Specify Location Button ===== */
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button {
            background-color: #1a0a2e !important;
            background: #1a0a2e !important;
            color: #ffffff !important;
            border: 1px solid #B429F9 !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            height: 38px !important;
            min-height: 38px !important;
            line-height: 38px !important;
            box-shadow: none !important;
            transform: none !important;
            transition: all 0.3s ease !important;
        }

        /* Hover, Focus, and Active states */
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button:hover,
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button:focus,
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button:active {
            background-color: #1a0a2e !important;
            background: #1a0a2e !important;
            color: #ffffff !important;
            border-color: #e81cff !important;
            box-shadow: 0 0 10px rgba(232, 28, 255, 0.4) !important;
        }

        /* Kill inner backgrounds */
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button *,
        div[data-testid="stButton"]:has(button[key="open_specify_location"]) button:hover * {
            color: #ffffff !important;
            background-color: transparent !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* ===== Related Resources Buttons ===== */
        .resource-btn-fao {
            background-color: #1a0a2e !important;
            color: #26C5F3 !important;
            padding: 10px 20px !important;
            border: none !important;
            border-radius: 8px !important;
            text-decoration: none !important;
            font-weight: bold !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3) !important;
            display: inline-block !important;
        }
        .resource-btn-fao:hover {
            box-shadow: 0 0 15px rgba(38, 197, 243, 0.6) !important;
            color: #ffffff !important;
        }
        .resource-btn-ihe {
            background-color: #1a0a2e !important;
            color: #26C5F3 !important;
            padding: 10px 20px !important;
            border: none !important;
            border-radius: 8px !important;
            text-decoration: none !important;
            font-weight: bold !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3) !important;
            display: inline-block !important;
        }
        .resource-btn-ihe:hover {
            box-shadow: 0 0 15px rgba(38, 197, 243, 0.6) !important;
            color: #ffffff !important;
        }

        /* Remove empty label spacing in Location Form */
        div[class*="st-key-location_form_wrap"] div[data-testid="stNumberInput"] label {
            display: none !important;
        }

        /* ===== UTM Input Formatting ===== */
        div[class*="st-key-location_form_wrap"] div[data-testid="stNumberInput"],
        div[class*="st-key-location_form_wrap"] div[data-testid="stSelectbox"] {
            margin-top: -10px !important;
            margin-bottom: 5px !important;
        }
        div[class*="st-key-location_form_wrap"] div[data-testid="stNumberInput"] input {
            text-align: center !important;
            font-weight: 600 !important;
            font-size: 14px !important;
        }
        div[class*="st-key-location_form_wrap"] div[data-testid="stSelectbox"] > div > div {
            background-color: #ffffff !important;
            border: 1px solid #c6c5c1 !important;
            border-radius: 8px !important;
            height: 38px !important;
            min-height: 38px !important;
        }
        div[class*="st-key-location_form_wrap"] div[data-testid="stSelectbox"] > div > div * {
            color: #1a0a2e !important;
            font-weight: 600 !important;
        }
        div[class*="st-key-location_form_wrap"] div[data-testid="stNumberInput"] label,
        div[class*="st-key-location_form_wrap"] div[data-testid="stSelectbox"] label {
            display: none !important;
        }

        /* Force link buttons to be blue */
        div[data-testid="stLinkButton"] {
            display: block !important;
            width: 100% !important;
        }
        div[data-testid="stLinkButton"] a {
            background-color: #0d41e1 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            height: 38px !important;
            min-height: 38px !important;
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            padding: 0 !important;
            text-decoration: none !important;
            box-shadow: none !important;
        }
        div[data-testid="stLinkButton"] a * {
            font-weight: 700 !important;
            font-size: 14px !important;
            color: #ffffff !important;
        }
        div[data-testid="stLinkButton"] a:hover {
            background-color: #004ecc !important;
            box-shadow: 0 2px 15px rgba(13, 65, 225, 0.4) !important;
        }
        div[data-testid="stLinkButton"] a:hover * {
            color: #ffffff !important;
        }

        /* ==========================================
           RESPONSIVE DESIGN FOR MOBILE & TABLET
           ========================================== */
        @media (max-width: 1024px) {
            div[data-testid="stHorizontalBlock"] {
                flex-direction: column !important;
                gap: 1rem !important;
            }
            .stFolium, iframe[title="streamlit_folium.st_folium"] {
                width: 100% !important;
                height: 500px !important;
            }
        }

        @media (max-width: 768px) {
            .banner-inner {
                flex-direction: column !important;
                align-items: flex-start !important;
                gap: 10px !important;
            }
            .banner-title h1 {
                font-size: 1.5rem !important;
            }
            .banner-title .welcome {
                font-size: 0.8rem !important;
            }
            div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-info_btn"]) {
                flex-wrap: wrap !important;
                justify-content: center !important;
            }
            .stSelectbox, .stButton, div[class*="st-key-"] {
                width: 100% !important;
            }
            div[style*="position: absolute;"][style*="right: 10px;"] {
                transform: scale(0.7) !important;
                transform-origin: right center !important;
            }
            .js-plotly-plot {
                height: 250px !important;
            }
        }

        @media (max-width: 768px) {
            footer {
                display: none !important;
            }
        }

        /* ===== FORCE WHITE TEXT ON DOWNLOAD AND LANGUAGE BUTTONS ===== */
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) *,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) *,
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) input,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) input {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Download"]) svg,
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) svg {
            fill: #ffffff !important;
            background-color: transparent !important;
        }

        /* Forcefully hide the X (clear button) inside the Language selectbox */
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) svg[aria-label="Clear"],
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) [data-baseweb="select"] svg[aria-label="Clear"],
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) [data-baseweb="select"] div[role="button"]:not(:last-child) {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            width: 0 !important;
            height: 0 !important;
            pointer-events: none !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Language"]) .st-emotion-cache-1gulkj5 {
            display: none !important;
        }

        /* ===== Make the About Video Smaller ===== */
        div[data-testid="stExpander"] video,
        div[data-testid="stVideo"] video {
            max-width: 500px !important;
            max-height: 300px !important;
            width: 100% !important;
            height: auto !important;
            border-radius: 8px !important;
        }

        /* ===== Constrain the About This Tool expander ===== */
        div[class*="st-key-about_wrap"] {
            max-width: 100% !important;
            width: 100% !important;
        }
        div[class*="st-key-about_wrap"] > div {
            max-width: 100% !important;
        }
        div[class*="st-key-about_wrap"] video {
            max-width: 100% !important;
            height: auto !important;
            border-radius: 8px !important;
        }

        /* ===== Change About This Tool expander header ===== */
        div[class*="st-key-about_wrap"] details summary,
        div[class*="st-key-about_wrap"] [data-testid="stExpander"] summary,
        div[class*="st-key-about_wrap"] [data-testid="stExpander"] > details > summary {
            background-color: #0061ff !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 8px !important;
            border: 2px solid #0061ff !important;
        }
        div[class*="st-key-about_wrap"] details summary p,
        div[class*="st-key-about_wrap"] details summary span,
        div[class*="st-key-about_wrap"] details summary svg {
            color: #ffffff !important;
            fill: #ffffff !important;
            font-weight: 700 !important;
        }

        /* ===== Donate + Contact Us + M&E Popover Buttons (unified) ===== */
        div[class*="st-key-donate_wrap"],
        div[class*="st-key-contact_wrap"],
        div[class*="st-key-me_wrap"] {
            max-width: 100% !important;
            width: 100% !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"],
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"],
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] {
            width: 100% !important;
            display: block !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] > div,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] > div,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] > div {
            width: 100% !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] button,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] button,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] button {
            background-color: #0061ff !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 8px !important;
            border: 2px solid #0061ff !important;
            height: 42px !important;
            width: 100% !important;
            padding: 0 12px !important;
            font-size: 14px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 8px !important;
            white-space: nowrap !important;
            overflow: visible !important;
            text-overflow: clip !important;
            transition: all 0.3s ease !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] button:hover,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] button:hover,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] button:hover {
            background-color: #004ecc !important;
            border-color: #004ecc !important;
            box-shadow: 0 2px 15px rgba(0, 97, 255, 0.4) !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] button *,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] button *,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] button * {
            color: #ffffff !important;
            fill: #ffffff !important;
            font-weight: 700 !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] button svg,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] button svg,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] button svg {
            display: none !important;
            visibility: hidden !important;
            width: 0 !important;
            height: 0 !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div {
            min-width: 320px !important;
            max-width: 400px !important;
            min-height: 360px !important;
            height: auto !important;
            padding: 20px !important;
            border-radius: 8px !important;
            background-color: #ffffff !important;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: flex-start !important;
        }
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div p,
        div[class*="st-key-donate_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div strong,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div p,
        div[class*="st-key-contact_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div strong,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div p,
        div[class*="st-key-me_wrap"] [data-testid="stPopover"] [data-baseweb="popover"] > div strong {
            color: #1a0a2e !important;
            font-size: 14px !important;
        }

        /* ===== Constrain and right-align the footer row ===== */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-about_wrap"]) {
            max-width: 1400px !important;
            margin-right: auto !important;
            margin-left: 0 !important;
            justify-content: flex-end !important;
            float: right !important;
        }

        /* ===== MAP LAYER CHIPS — dark purple (override default blue/green) ===== */
        div[class*="st-key-map_layer_chip_"] .stButton > button,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"],
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="secondary"] {
            background-color: #1a0a2e !important;
            background: #1a0a2e !important;
            color: #ffffff !important;
            border: 1px solid #B429F9 !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            height: 38px !important;
            min-height: 38px !important;
            width: 100% !important;
            padding: 0 12px !important;
            transition: all 0.3s ease !important;
            box-shadow: none !important;
            transform: none !important;
            white-space: nowrap !important;
            overflow: visible !important;
            text-overflow: clip !important;
        }

        div[class*="st-key-map_layer_chip_"] .stButton > button:hover,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"]:hover,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="secondary"]:hover {
            background-color: #1a0a2e !important;
            border-color: #e81cff !important;
            box-shadow: 0 0 10px rgba(232, 28, 255, 0.4) !important;
            color: #ffffff !important;
        }

        div[class*="st-key-map_layer_chip_"] .stButton > button *,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"] *,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="secondary"] * {
            color: #ffffff !important;
            fill: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* The SELECTED chip — bright purple */
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"] {
            background-color: #B429F9 !important;
            background: #B429F9 !important;
            border-color: #e81cff !important;
            box-shadow: 0 0 12px rgba(232, 28, 255, 0.7) !important;
        }

        /* ===== Keep Map Layer chips dark purple even when selected ===== */
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"],
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"]:hover,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"]:focus,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"]:active {
            background-color: #1a0a2e !important;
            background: #1a0a2e !important;
            color: #ffffff !important;
            border: 1px solid #B429F9 !important;
            box-shadow: none !important;
            transform: none !important;
        }

        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"] *,
        div[class*="st-key-map_layer_chip_"] .stButton > button[kind="primary"]:hover * {
            color: #ffffff !important;
            fill: #ffffff !important;
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* ===== Hide ONLY the X icon inside the Region selectbox (keep arrow + text) ===== */
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) button[aria-label="Open"] svg[data-testid="stSelectboxClearIcon"],
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) [data-testid="stClearButton"],
        div[data-testid="stSelectbox"]:has(input[aria-label="Region"]) .st-emotion-cache-1gulkj5 {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            width: 0 !important;
            height: 0 !important;
            pointer-events: none !important;
        } 
        
        /* ===== Fallback — hide the SECOND svg inside the Open button ===== */
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            width: 0 !important;
            height: 0 !important;
            pointer-events: none !important;
        }

        /* ===== PAGE TABS (top of page — Groundwater / Surface Water / Dams) ===== */
        div[class*="st-key-tab_gw_btn"] .stButton > button,
        div[class*="st-key-tab_sw_btn"] .stButton > button,
        div[class*="st-key-tab_dams_btn"] .stButton > button {
            background-color: #2d2d2d !important;
            background: #2d2d2d !important;
            color: #ffffff !important;
            border: none !important;
            border-right: 3px solid #a8f368 !important;
            border-radius: 0 !important;
            height: 42px !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            letter-spacing: 0.5px !important;
            text-transform: uppercase !important;
        }

        div[class*="st-key-tab_gw_btn"] .stButton > button[kind="primary"],
        div[class*="st-key-tab_sw_btn"] .stButton > button[kind="primary"],
        div[class*="st-key-tab_dams_btn"] .stButton > button[kind="primary"] {
            background-color: #a8f368 !important;
            background: #a8f368 !important;
            color: #1a0a2e !important;
            border-right: 3px solid #a8f368 !important;
        }

        div[class*="st-key-tab_gw_btn"] .stButton > button:hover,
        div[class*="st-key-tab_sw_btn"] .stButton > button:hover,
        div[class*="st-key-tab_dams_btn"] .stButton > button:hover {
            background-color: #3d3d3d !important;
            border-right: 3px solid #a8f368 !important;
            color: #ffffff !important;
        }

        div[class*="st-key-tab_gw_btn"] .stButton > button p,
        div[class*="st-key-tab_sw_btn"] .stButton > button p,
        div[class*="st-key-tab_dams_btn"] .stButton > button p {
            font-weight: 700 !important;
            font-size: 14px !important;
        }

        /* Remove gap between the three tab buttons + pull up to banner */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-tab_gw_btn"]) {
            gap: 0 !important;
            margin-bottom: -10px !important;
        }

    </style>
    """
    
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

    # ---- Navigation Buttons (6 columns with date range + view month) ----
    st.markdown("---")
    nav_col1, nav_col2, nav_col3, nav_col_month, nav_col_range, nav_col6, nav_col7 = st.columns([1, 1, 1, 1, 1.2, 1.2, 1.1])
    
    _abs_active = st.session_state.selected_parameter in ("abstraction_mm", "abstraction_m3")
    _rc_active = st.session_state.selected_parameter in ("recharge_mm", "recharge_m3")

    if "selected_location" not in st.session_state:
        st.session_state.selected_location = "subnational"

    # --- Column 1: Region Dropdown ---
    with nav_col1:
        if "selected_location" not in st.session_state:
            st.session_state.selected_location = "erbil_shamamk"

        # 1. The translated labels using city_* keys
        loc_labels = [
            f"▼ {t('nav_subnational')}",
            f"    {t('city_erbil')}",
            f"▼ {t('nav_national')}",
            f"    {t('city_duhok')}",
            f"    {t('city_hawler')}",
            f"    {t('city_sulaimaniy')}",
            f"    {t('city_halabja')}"
        ]

        # 2. The mapping using the SAME translated labels
        mapping_loc = {
            f"▼ {t('nav_subnational')}": "subnational_header",
            f"    {t('city_erbil')}": "erbil_shamamk",
            f"▼ {t('nav_national')}": "national_header",
            f"    {t('city_duhok')}": "duhok",
            f"    {t('city_hawler')}": "hawler",
            f"    {t('city_sulaimaniy')}": "sulaimaniy",
            f"    {t('city_halabja')}": "halabja"
        }

        # Determine current index from selected_location
        current_loc_map = {
            "erbil_shamamk": f"    {t('city_erbil')}",
            "duhok": f"    {t('city_duhok')}",
            "hawler": f"    {t('city_hawler')}",
            "sulaimaniy": f"    {t('city_sulaimaniy')}",
            "halabja": f"    {t('city_halabja')}",
        }
        current_loc_label = current_loc_map.get(
            st.session_state.selected_location,
            f"    {t('city_erbil')}"
        )
        current_idx = loc_labels.index(current_loc_label) if current_loc_label in loc_labels else 1

        selected_label = st.selectbox(
            "Region",
            options=loc_labels,
            index=current_idx,
            key="region_selector",
            label_visibility="collapsed"
        )

        # 3. Handle the selection
        if selected_label is not None:
            if selected_label in [f"▼ {t('nav_subnational')}", f"▼ {t('nav_national')}"]:
                pass
            else:
                new_location = mapping_loc.get(selected_label, "erbil_shamamk")

                if new_location != st.session_state.selected_location:
                    st.session_state.selected_location = new_location
                    st.rerun()

    # --- Column 2: Abstraction Dropdown ---
    with nav_col2:
        abs_options = ["Off", "abstraction_mm", "abstraction_m3"]
        
        abs_labels = [f"🔴 {t('nav_abstraction_mm')} (Off)", f"🟢 {t('nav_abstraction_mm')}", f"🟢 {t('nav_abstraction_m3')}"]
        
        current_abs = st.session_state.get("sel_abs", "abstraction_mm")
        current_abs_idx = abs_options.index(current_abs) if current_abs in abs_options else 1

        selected_abs_label = st.selectbox(
            "Abstraction", 
            options=abs_labels,
            index=current_abs_idx,
            key="abs_selector",
            label_visibility="collapsed"
        )
        
        new_abs = abs_options[abs_labels.index(selected_abs_label)]
        if new_abs != current_abs:
            st.session_state.sel_abs = new_abs
            # If Abstraction is turned ON, turn OFF Recharge and Analysis
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 3: Recharge Dropdown ---
    with nav_col3:
        rc_options = ["Off", "recharge_mm", "recharge_m3"]
        
        rc_labels = [f"🔴 {t('nav_recharge_mm')} (Off)", f"🟢 {t('nav_recharge_mm')}", f"🟢 {t('nav_recharge_m3')}"]
        
        current_rc = st.session_state.get("sel_rc", "Off")
        current_rc_idx = rc_options.index(current_rc) if current_rc in rc_options else 0

        selected_rc_label = st.selectbox(
            "Recharge", 
            options=rc_labels,
            index=current_rc_idx,
            key="rc_selector",
            label_visibility="collapsed"
        )
        
        new_rc = rc_options[rc_labels.index(selected_rc_label)]
        if new_rc != current_rc:
            st.session_state.sel_rc = new_rc
            # If Recharge is turned ON, turn OFF Abstraction and Analysis
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- Column 4: Analysis Dropdown (Native Selectbox) ---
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
            f"    🟢 {t('nav_pwl')}"
        ]

        current_ana = st.session_state.get("sel_ana", "Off")
        current_ana_idx = ana_options.index(current_ana) if current_ana in ana_options else 0

        selected_ana_label = st.selectbox(
            "Analysis", 
            options=ana_labels,
            index=current_ana_idx,
            key="analysis_selector",
            label_visibility="collapsed"
        )

        selected_idx = ana_labels.index(selected_ana_label)
        new_ana = ana_options[selected_idx]
        
        if new_ana != "climate_header" and new_ana != current_ana:
            st.session_state.sel_ana = new_ana
            # Reset map state on layer change
            st.session_state.map_generated = False
            st.session_state.applied_map_layer = None
            st.rerun()

    # --- START DATE & END DATE ---
    try:
        asset_path = cfg["asset_path"]
        assets = get_ee_assets(asset_path)
        if assets:
            asset_dates = [d for d in (parse_asset_date(a) for a in assets) if d is not None]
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

    # ---- INLINE TARGET DATE FORM (Positioned under Start/End Date) ----
    if st.session_state.get("active_cal"):
        active = st.session_state.get("active_cal")
        
        col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 1, 1, 1, 1.2, 1.2, 1.1])
        
        if active == "start":
            form_col = col5
        else:
            form_col = col6
        
        with form_col:
            st.markdown("""
            <style>
            div[class*="st-key-date_form_wrap"] {
                background-color: #ffffff !important;
                border: 2px solid #c6c5c1 !important;
                border-radius: 12px !important;
                padding: 15px 20px !important;
                width: 100% !important;
                max-width: 260px !important; 
                margin-top: 1px !important;
                margin-bottom: 1px !important;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2) !important;
            }
            div[class*="st-key-date_form_wrap"] h3,
            div[class*="st-key-date_form_wrap"] h4,
            div[class*="st-key-date_form_wrap"] label,
            div[class*="st-key-date_form_wrap"] p,
            div[class*="st-key-date_form_wrap"] .stMarkdown {
                color: #1a0a2e !important;
            }
            div[class*="st-key-date_form_wrap"] h3 {
                font-size: 16px !important; 
                margin-bottom: 5px !important;
                margin-top: 0px !important;
                color: #1a0a2e !important;
            }
            div[class*="st-key-date_form_wrap"] h3 a {
                display: none !important;
            }
            div[class*="st-key-date_form_wrap"] div[data-baseweb="select"] > div {
                background-color: #f0f2f6 !important;
                border: 1px solid #e0e0e0 !important;
                border-radius: 8px !important;
            }
            div[class*="st-key-date_form_wrap"] div[data-baseweb="select"] * {
                color: #1a0a2e !important;
                fill: #1a0a2e !important;
            }
            div[class*="st-key-date_form_wrap"] button:not([kind="primary"]) {
                background-color: #ffffff !important;
                color: #1a0a2e !important;
                border: 1px solid #c6c5c1 !important;
                border-radius: 6px !important;
                font-size: 12px !important;
                padding: 4px 8px !important;
                height: 32px !important;
                min-height: 32px !important;
            }
            div[class*="st-key-date_form_wrap"] button:not([kind="primary"]):hover {
                background-color: #f0f2f6 !important;
            }
        div[class*="st-key-date_form_wrap"] button[kind="primary"] {
            background-color: #60efff !important; /* Cyan color */
            color: #1a0a2e !important; /* Dark text for contrast */
            border: none !important;
            font-size: 12px !important;
            padding: 4px 8px !important;
            height: 32px !important;
            min-height: 32px !important;
            border-radius: 6px !important;
            font-weight: 700 !important;
        }
        
        div[class*="st-key-date_form_wrap"] button[kind="primary"]:hover {
            background-color: #4cd6e6 !important; /* Slightly darker cyan on hover */
        }
            </style>
            """, unsafe_allow_html=True)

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
    assets = [
        a for a in assets
        if start_ym <= "_".join(a.split("_")[-2:]) <= end_ym
    ]

    ranged_months = sorted({"_".join(a.split("_")[-2:]) for a in assets})
    st.session_state.ranged_months_disp = [m.replace("_", "-") for m in ranged_months]

    with nav_col7:
        if st.button("🚀 " + t("generate_analysis"), key="top_generate", use_container_width=True, type="primary"):
            st.session_state.map_generated = True

            # Commit the selected region (deferred to Generate)
            st.session_state["applied_region"] = st.session_state.get("selected_location", "erbil_shamamk")

            # === Priority: dropdowns first, then chip ===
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

            # Pick the first active parameter for the map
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
                '<span style="margin-right: 5px;">&#128197;</span> ' + start_str +
            '</div>'
            '<div style="flex-grow: 1; height: 4px; background: linear-gradient(90deg, #F1515E, #F1515E); margin: 0 20px; border-radius: 2px; position: relative;">'
                '<div style="position: absolute; top: -4px; left: 0; width: 12px; height: 12px; background: #F1515E; border-radius: 50%;"></div>'
                '<div style="position: absolute; top: -4px; right: 0; width: 12px; height: 12px; background: #F1515E; border-radius: 50%;"></div>'
            '</div>'
            '<div style="background: #555; color: white; padding: 2px 15px; border-radius: 15px; font-weight: bold; font-size: 12px;">'
                '<span style="margin-right: 5px;">&#128197;</span> ' + end_str +
            '</div>'
        '</div>'
    )
    st.markdown(timeline_html, unsafe_allow_html=True)
    st.markdown("---")

    # ---- Session state ----
    defaults = {
        "last_clicked": None,
        "map_generated": False,
        "current_parameter": "abstraction_mm",
        "current_date": None,
        "time_series_data": None,
        "current_country": selected_country,
        "regional_summary_data": None,
        "stats_abstraction": None,
        "stats_recharge": None,
        "stats_analysis": None,
        "applied_map_layer": None,
        "applied_region": None,        # ← NEW LINE
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default

    if st.session_state.current_country != selected_country:
        st.session_state.current_country = selected_country
        st.session_state.map_generated = False
        st.session_state.last_clicked = None
        st.session_state.time_series_data = None
        st.session_state.regional_summary_data = None

    if st.session_state.selected_date_str is None:
        try:
            asset_path = cfg["asset_path"]
            assets = get_ee_assets(asset_path)
            if assets:
                asset_dates = [d for d in (parse_asset_date(a) for a in assets) if d is not None]
                if asset_dates:
                    latest_date = max(asset_dates)
                    st.session_state.selected_date_str = latest_date.strftime("%Y-%m")
        except:
            pass

    # ---- Main content ----
    with st.container():
        if not st.session_state.map_generated:
            st.markdown(f"### 📊 {t('statistics')}")
            
            st.markdown(f"**{t('nav_abstraction_mm')}**")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(t('minimum'), "—")
            with col2:
                st.metric(t('maximum'), "—")
            with col3:
                st.metric(t('mean'), "—")
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown(f"**{t('nav_recharge_mm')}**")
            col4, col5, col6 = st.columns(3)
            with col4:
                st.metric(t('minimum'), "—")
            with col5:
                st.metric(t('maximum'), "—")
            with col6:
                st.metric(t('mean'), "—")
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown(f"**{t('nav_analysis')}**")
            col7, col8, col9 = st.columns(3)
            with col7:
                st.metric(t('minimum'), "—")
            with col8:
                st.metric(t('maximum'), "—")
            with col9:
                st.metric(t('mean'), "—")
                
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
                                        tuple(assets),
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
                        asset = next((a for a in assets if search_p in a and selected_ym in a), None)
                        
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
                                a for a in assets
                                if start_ym <= "_".join(a.split("_")[-2:]) <= end_ym
                            ]
                        else:
                            ranged_assets = assets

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

    # ---- Related Resources ----
    st.markdown(f"### {t('related_resources')}")
    st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

    resources_html = """<div style="display: flex; gap: 15px; flex-wrap: wrap;"> <a href="https://data.apps.fao.org/wapor/?lang=en" target="_blank" class="resource-btn-fao"> 🌍 FAO WaPOR Data Portal </a> <a href="https://www.un-ihe.org/" target="_blank" class="resource-btn-ihe"> 🎓 IHE Delft Institute for Water Education </a> </div>"""

    st.markdown(resources_html, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ---- Footer: About This Tool + Contact Us + Donate + M&E (side-by-side) ----
    col_about, col_contact, col_donate, col_me = st.columns([1, 1, 1, 1])

    with col_about:
        with st.container(key="about_wrap"):
            with st.expander(t("about_tool")):
                video_filename = t("about_video")
                video_url = f"https://raw.githubusercontent.com/Amer-2026/Groundwater-Analysis-Dashboard-ERBIL/main/{video_filename.replace(' ', '%20')}"
                try:
                    st.video(video_url)
                except Exception as e:
                    st.warning(f"Could not load video: {e}")

    with col_contact:
        with st.container(key="contact_wrap"):
            with st.popover(t("contact_tool"), use_container_width=True):
                st.markdown(t("contact_text"))

    with col_donate:
        with st.container(key="donate_wrap"):
            with st.popover(t("donate_tool"), use_container_width=True):
                st.markdown(t("donate_text"))

    with col_me:
        with st.container(key="me_wrap"):
            with st.popover(t("me_tool"), use_container_width=True):
                st.markdown(t("me_text"))

    # Invisible spacer so popovers open downward
    st.markdown("<div style='height: 500px;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
