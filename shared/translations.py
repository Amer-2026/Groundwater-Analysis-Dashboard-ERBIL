import base64
import pyproj
import mgrs
import uuid

import streamlit as st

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
        # ---- Surface Water ----
        "nav_river_basin": "River / Basin",
        ...
        "nav_wqi": "Water Quality Index",
        "tab_groundwater": "GROUNDWATER",

        # ---- Surface Water ----
        "nav_river_basin": "River / Basin",
        "nav_all_basins": "All Basins",
        "basin_greater_zab": "Greater Zab",
        "basin_lesser_zab": "Lesser Zab",
        "basin_sirwan": "Sirwan-Diyala",
        "basin_khabur": "Khabur",
        "basin_local_wadies": "Local Wadies",

        "nav_flow": "Flow & Hydrology",
        "nav_river_discharge": "River Discharge (m³/s)",
        "nav_runoff": "Runoff (mm)",
        "nav_streamflow_anomaly": "Streamflow Anomaly",
        "nav_baseflow_index": "Baseflow Index",

        "nav_storage": "Storage & Reservoirs",
        "nav_reservoir_level": "Reservoir Level (m)",
        "nav_reservoir_storage": "Reservoir Storage (MCM)",
        "nav_storage_change": "Storage Change",
        "nav_inflow_outflow": "Inflow / Outflow",

        "floods_btn": "🌊 Floods",
        "nav_flood_susceptibility": "Flood Susceptibility",
        "nav_flood_extent": "Flood Extent (km²)",
        "nav_heavy_rainfall": "Heavy Rainfall Trigger (mm)",
        "nav_flood_risk_zones": "Flood Risk Zones",
        "nav_historical_floods": "Historical Flood Events",

        "nav_water_quality": "Water Quality",
        "nav_turbidity": "Turbidity",
        "nav_salinity_ec": "Salinity / EC",
        "nav_water_temp": "Water Temperature",
        "nav_wqi": "Water Quality Index",
        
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
        # ---- Surface Water ----
        "nav_river_basin": "River / Basin",
        ...
        "nav_wqi": "Water Quality Index",

        # ---- Surface Water ----
        "nav_river_basin": "النهر / الحوض",
        "nav_all_basins": "جميع الأحواض",
        "basin_greater_zab": "الزاب الكبير",
        "basin_lesser_zab": "الزاب الصغير",
        "basin_sirwan": "سيروان - ديالى",
        "basin_khabur": "الخابور",
        "basin_local_wadies": "الأودية المحلية",

        "nav_flow": "التدفق والهيدرولوجيا",
        "nav_river_discharge": "تصريف النهر (م³/ث)",
        "nav_runoff": "الجريان السطحي (مم)",
        "nav_streamflow_anomaly": "شذوذ التدفق",
        "nav_baseflow_index": "مؤشر التدفق الأساسي",

        "nav_storage": "الخزن والخزانات",
        "nav_reservoir_level": "مستوى الخزان (م)",
        "nav_reservoir_storage": "خزن الخزان (مليون م³)",
        "nav_storage_change": "تغير الخزن",
        "nav_inflow_outflow": "الداخل / الخارج",

        "floods_btn": "🌊 الفيضانات",
        "nav_flood_susceptibility": "قابلية الفيضان",
        "nav_flood_extent": "امتداد الفيضان (كم²)",
        "nav_heavy_rainfall": "محفز الأمطار الغزيرة (مم)",
        "nav_flood_risk_zones": "مناطق خطر الفيضان",
        "nav_historical_floods": "أحداث الفيضانات التاريخية",

        "nav_water_quality": "جودة المياه",
        "nav_turbidity": "العكارة",
        "nav_salinity_ec": "الملوحة / التوصيل الكهربائي",
        "nav_water_temp": "درجة حرارة المياه",
        "nav_wqi": "مؤشر جودة المياه",
        "tab_groundwater": "GROUNDWATER",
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
        # ---- Surface Water ----
        "nav_river_basin": "River / Basin",
        ...
        "nav_wqi": "Water Quality Index",

        # ---- Surface Water ----
        "nav_river_basin": "ڕووبار / حەوضە",
        "nav_all_basins": "هەموو حەوضەکان",
        "basin_greater_zab": "زابی گەورە",
        "basin_lesser_zab": "زابی بچووک",
        "basin_sirwan": "سیروان - دیالە",
        "basin_khabur": "خابور",
        "basin_local_wadies": "دۆڵە ناوخۆییەکان",

        "nav_flow": "ڕژان و هیدرۆلۆجیا",
        "nav_river_discharge": "ڕژانی ڕووبار (م³/چ)",
        "nav_runoff": "ڕژانی سەرزەوی (مم)",
        "nav_streamflow_anomaly": "لادانی ڕژان",
        "nav_baseflow_index": "پێوەرەی ڕژانی بنەڕەتی",

        "nav_storage": "خەزن و بەنداوەکان",
        "nav_reservoir_level": "ئاستی خەزن (م)",
        "nav_reservoir_storage": "خەزنی بەنداو (ملیۆن م³)",
        "nav_storage_change": "گۆڕانی خەزن",
        "nav_inflow_outflow": "هاتنەژوورەوە / چوونەدەرەوە",

        "floods_btn": "🌊 لافاوەکان",
        "nav_flood_susceptibility": "ئەگەری لافاو",
        "nav_flood_extent": "بڵاوبوونەوەی لافاو (كم²)",
        "nav_heavy_rainfall": "هۆکاری بارانبارینی توند (مم)",
        "nav_flood_risk_zones": "ناوچەکانی مەترسی لافاو",
        "nav_historical_floods": "ڕووداوەکانی لافاوی مێژوویی",

        "nav_water_quality": "کوالێتی ئاو",
        "nav_turbidity": "تێکەڵاوی",
        "nav_salinity_ec": "شۆڕی / گەیاندنی کارەبا",
        "nav_water_temp": "پلەی گەرمی ئاو",
        "nav_wqi": "پێوەرەی کوالێتی ئاو",
        "tab_groundwater": "GROUNDWATER",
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
