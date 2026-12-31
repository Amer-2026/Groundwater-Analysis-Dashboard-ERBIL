# ---- DARK THEME CSS ----
css_content = r'''<style>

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
            background: linear-gradient(135deg, #0d41e1 0%, #07c8f9 100%) !important;
            padding: 1rem 3rem 1rem 3rem;
            margin: 0 0 34px 0 !important;   /* <-- add 18px bottom margin */
            color: #ffffff !important;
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
            margin-top: 18px !important; /* <--- REDUCED FROM 20px TO 5px */
            margin-bottom: 18px !important; /* Keeps space below */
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
        
        /* ===== PAGE TABS (top of page — Groundwater / Surface Water / Dams) ===== */
        /* Remove default gap + center padding from the row holding the 3 tab columns */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-tab_gw_btn"]) {
            gap: 0 !important;
            column-gap: 0 !important;
            margin-top: 0 !important;
            margin-bottom: 0 !important;
            justify-content: flex-start !important;
            width: fit-content !important;
        }

        /* Make each column shrink to its button width */
        div[data-testid="stColumn"]:has(div[class*="st-key-tab_gw_btn"]),
        div[data-testid="stColumn"]:has(div[class*="st-key-tab_sw_btn"]),
        div[data-testid="stColumn"]:has(div[class*="st-key-tab_dams_btn"]) {
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }

        div[class*="st-key-tab_gw_btn"] .stButton,
        div[class*="st-key-tab_sw_btn"] .stButton,
        div[class*="st-key-tab_dams_btn"] .stButton {
            display: flex !important;
            justify-content: flex-start !important;
            width: auto !important;
        }

        div[class*="st-key-tab_gw_btn"] .stButton > button,
        div[class*="st-key-tab_sw_btn"] .stButton > button,
        div[class*="st-key-tab_dams_btn"] .stButton > button,
        div[class*="st-key-tab_gw_btn"] .stButton > button[kind="primary"],
        div[class*="st-key-tab_sw_btn"] .stButton > button[kind="primary"],
        div[class*="st-key-tab_dams_btn"] .stButton > button[kind="primary"] {
            background-color: #2d2d2d !important;
            background: #2d2d2d !important;
            color: #ffffff !important;
            border: none !important;
            border-right: 3px solid #a8f368 !important;
            border-radius: 0 !important;
            height: 42px !important;
            min-height: 42px !important;
            width: auto !important;
            min-width: 180px !important;
            padding: 0 28px !important;
            font-weight: 700 !important;
            font-size: 16px !important;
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
            font-size: 16px !important;
        }

        /* Pull the tabs flush against the top of the banner */
        div[data-testid="stVerticalBlock"]:has(div[class*="st-key-tab_gw_btn"]) {
            gap: 0 !important;
        }

        /* Ensure the banner starts immediately below the tabs */
        div[class*="st-key-tab_gw_btn"] ~ div .banner,
        div[data-testid="stVerticalBlock"]:has(div[class*="st-key-tab_gw_btn"]) + div .banner {
            margin-top: 0 !important;
        }

        .banner {
            margin-top: 0 !important;
        }

        /* ===== Remove ALL top whitespace above the tabs ===== */
        header[data-testid="stHeader"],
        .stApp > header,
        div[data-testid="stToolbar"] {
            display: none !important;
            height: 0 !important;
            min-height: 0 !important;
            max-height: 0 !important;
        }

        /* Streamlit's main wrapper — kill default top padding */
        section[data-testid="stMain"],
        section.main,
        div[data-testid="stAppViewContainer"],
        div[data-testid="stAppViewContainer"] > section {
            padding-top: 0 !important;
            margin-top: 0 !important;
        }

        /* The block container that actually adds the big top padding */
        .block-container,
        div[data-testid="stAppViewBlockContainer"],
        div[data-testid="stMainBlockContainer"],
        div[class*="stMainBlockContainer"] {
            padding-top: 0 !important;
            margin-top: 0 !important;
        }

        /* First vertical block inside main — no top gap */
        section[data-testid="stMain"] > div > div > div[data-testid="stVerticalBlock"],
        div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] {
            padding-top: 0 !important;
            margin-top: 0 !important;
        }

        /* Keep the tab row visible and flush at the top */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-tab_gw_btn"]) {
            margin-top: 0 !important;
            padding-top: 12px !important;
        }

        /* Add space between the top-right button row (Info/Reset/Download/Language) and the blue divider */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-info_btn"]) {
            margin-bottom: 18px !important;
            padding-bottom: 0 !important;
        }

        /* Add space between the Start/End Date buttons row and the timeline bar below */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-btn_start_cal_top"]) {
            margin-bottom: 14px !important;
        }
        
        /* Add breathing room above the Related Resources heading */
        div[data-testid="stMarkdownContainer"]:has(h3:contains("Related Resources")),
        div[data-testid="stMarkdownContainer"]:has(h3:contains("الموارد ذات الصلة")),
        div[data-testid="stMarkdownContainer"]:has(h3:contains("سەرچاوە پەیوەندیدارەکان")) {
            margin-top: 25px !important;
            padding-top: 10px !important;
        }

        /* Add space between the blue divider line and the map header/chips/specify-location row */
        div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-open_specify_location"]) {
            margin-top: 18px !important;
            padding-top: 0 !important;
        }

</style>'''
