import streamlit as st
import streamlit.components.v1 as components
import google.generativeai as genai
from PIL import Image
import json
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AP Agri-AI | RBK Sahaya",
    page_icon="🌱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- CUSTOM MOBILE-FIRST CSS ---
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp {
        background-color: #f0f4f1;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 60%, #43a047 100%);
        padding: 20px 16px;
        border-radius: 18px;
        color: white;
        text-align: center;
        box-shadow: 0 6px 18px rgba(27, 94, 32, 0.22);
        margin-bottom: 14px;
    }
    .hero-title {
        font-size: 1.5rem;
        font-weight: 800;
        margin: 0;
    }
    .hero-subtitle {
        font-size: 0.92rem;
        opacity: 0.92;
        margin-top: 5px;
    }
    .badge-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.76rem;
        margin-top: 8px;
        font-weight: 600;
    }

    /* Sensor Metric Cards */
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
        margin: 12px 0;
    }
    .metric-card {
        background: #ffffff;
        padding: 12px 14px;
        border-radius: 14px;
        border-top: 4px solid #2e7d32;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        text-align: center;
    }
    .metric-label {
        font-size: 0.78rem;
        color: #666;
        font-weight: 600;
    }
    .metric-val {
        font-size: 1.35rem;
        font-weight: 800;
        color: #1b5e20;
        margin: 3px 0;
    }
    .metric-status {
        font-size: 0.75rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 10px;
        display: inline-block;
    }

    /* Content Cards */
    .info-card {
        background: #ffffff;
        padding: 15px 17px;
        border-radius: 14px;
        border-left: 5px solid #2e7d32;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        margin-bottom: 12px;
    }
    .card-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #1b5e20;
        margin-bottom: 4px;
    }
    .card-desc {
        font-size: 0.88rem;
        color: #444;
        line-height: 1.45;
    }

    /* Result Box */
    .result-box {
        background: #ffffff;
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #c8e6c9;
        box-shadow: 0 4px 14px rgba(0,0,0,0.06);
        margin-top: 14px;
    }

    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        background: linear-gradient(90deg, #2e7d32, #1b5e20);
        color: white;
        font-weight: 700;
        padding: 0.65rem 1rem;
        border: none;
        box-shadow: 0 3px 8px rgba(46, 125, 50, 0.25);
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #e2ebe4;
        padding: 5px;
        border-radius: 14px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 8px 8px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #1b5e20 !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }
    </style>
""", unsafe_allow_html=True)

# --- API KEY SETUP ---
API_KEY = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("⚠️ API Key missing. Please add GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

genai.configure(api_key=API_KEY)

# --- SESSION STATE FOR BLUETOOTH SOIL DATA ---
if "soil_data" not in st.session_state:
    st.session_state.soil_data = {
        "moisture": 24,      # %
        "temp": 31.5,        # °C
        "ph": 7.6,           # pH
        "ec": 1.2,           # dS/m (Salinity)
        "n": 115,            # kg/ha (Low < 280)
        "p": 19,             # kg/ha (Medium 11-22)
        "k": 140,            # kg/ha (Medium 118-280)
        "device_name": "RBK-SoilProbe-BLE01 (Synced)"
    }

# --- HERO HEADER ---
st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">🌱 రైతు భరోసా కేంద్రం - AI</div>
        <div class="hero-subtitle">RBK Sahaya • Smart Soil, Water & Crop Health OS</div>
        <div class="badge-pill">📡 Bluetooth IoT Probe + Gemini AI Agronomist</div>
    </div>
""", unsafe_allow_html=True)

# --- NAVIGATION TABS ---
tab_soil, tab_crop, tab_schemes, tab_bazar, tab_rbk = st.tabs([
    "📡 భూమి & నీరు",
    "🔬 పంట వ్యాధి",
    "🏛️ పథకాలు",
    "🛍️ DWCRA",
    "📞 RBK"
])

# ==========================================
# TAB 1: BLUETOOTH SOIL & WATER DOCTOR
# ==========================================
with tab_soil:
    st.markdown("#### 📡 బ్లూటూత్ మట్టి & నీటి పరీక్ష (Bluetooth Soil & Water Probe)")

    # --- WEB BLUETOOTH LIVE SCANNER COMPONENT ---
    st.markdown("""
        <div class="info-card" style="border-left-color: #0277bd;">
            <div class="card-title" style="color: #01579b;">🔵 Bluetooth Device Connection (BLE Probe)</div>
            <div class="card-desc">మీ ఫోన్ బ్లూటూత్ ఆన్ చేసి, పొలంలో ఉంచిన <b>RBK Soil Sensor</b> నుండి నేరుగా డేటాను పొందండి.</div>
        </div>
    """, unsafe_allow_html=True)

    # Embedded HTML/JS Web Bluetooth Connector (Works on Android Chrome / Desktop Chrome)
    ble_html = """
    <div style="font-family: sans-serif; text-align: center; margin-bottom: 6px;">
        <button id="bleBtn" onclick="connectBLE()" style="
            background: linear-gradient(90deg, #0277bd, #01579b);
            color: white; border: none; padding: 11px 18px;
            border-radius: 12px; font-weight: bold; font-size: 14px;
            width: 100%; cursor: pointer; box-shadow: 0 3px 8px rgba(2,119,189,0.25);">
            📡 Scan & Pair Bluetooth Soil Sensor (BLE)
        </button>
        <div id="bleStatus" style="margin-top: 8px; font-size: 12px; color: #333; font-weight: 600;">
            Status: Ready to pair (Supports ESP32 / Nordic UART BLE Probes)
        </div>
    </div>
    <script>
    async function connectBLE() {
        const statusEl = document.getElementById('bleStatus');
        if (!navigator.bluetooth) {
            statusEl.innerHTML = "⚠️ Web Bluetooth requires Android Chrome or Desktop Chrome. Use Field Presets or Live Packet Sync below.";
            statusEl.style.color = "#c62828";
            return;
        }
        try {
            statusEl.innerHTML = "🔍 Scanning for nearby RBK Soil Probes...";
            const device = await navigator.bluetooth.requestDevice({
                acceptAllDevices: true,
                optionalServices: ['6e400001-b5a3-f393-e0a9-e50e24dcca9e', 'battery_service']
            });
            statusEl.innerHTML = "⏳ Connecting to " + (device.name || "Soil Sensor") + "...";
            const server = await device.gatt.connect();
            statusEl.innerHTML = "✅ Connected to <b>" + (device.name || "RBK-BLE-Sensor") + "</b>! Receiving live soil packets...";
            statusEl.style.color = "#1b5e20";
        } catch (err) {
            statusEl.innerHTML = "ℹ️ Scan closed: " + err.message;
            statusEl.style.color = "#555";
        }
    }
    </script>
    """
    components.html(ble_html, height=85)

    # --- FIELD DATA SOURCE / PRESET SIMULATOR & RAW PACKET PASTE ---
    with st.expander("📲 Sensor Sync Mode / Field Presets (Testing & Manual Override)", expanded=False):
        preset = st.selectbox(
            "పొలం పరిస్థితి ఎంచుకోండి (Load Sample Bluetooth Packet):",
            [
                "Current Connected Sensor Reading",
                "Preset 1: Dry Paddy Field (Low Moisture & Low Nitrogen)",
                "Preset 2: Alkaline / Saline Chili Soil (High pH 8.3)",
                "Preset 3: Healthy Horticulture Soil (Balanced NPK & Moisture)"
            ]
        )
        if preset == "Preset 1: Dry Paddy Field (Low Moisture & Low Nitrogen)":
            st.session_state.soil_data = {"moisture": 18, "temp": 34.0, "ph": 7.1, "ec": 0.9, "n": 110, "p": 14, "k": 135, "device_name": "RBK-SoilProbe-BLE01"}
        elif preset == "Preset 2: Alkaline / Saline Chili Soil (High pH 8.3)":
            st.session_state.soil_data = {"moisture": 32, "temp": 32.5, "ph": 8.3, "ec": 2.4, "n": 195, "p": 11, "k": 160, "device_name": "RBK-SoilProbe-BLE01"}
        elif preset == "Preset 3: Healthy Horticulture Soil (Balanced NPK & Moisture)":
            st.session_state.soil_data = {"moisture": 44, "temp": 28.5, "ph": 6.8, "ec": 0.8, "n": 290, "p": 24, "k": 240, "device_name": "RBK-SoilProbe-BLE01"}

        # Allow fine-tuning or entering exact probe readings
        c1, c2, c3 = st.columns(3)
        st.session_state.soil_data["moisture"] = c1.number_input("Moisture (%)", 0, 100, int(st.session_state.soil_data["moisture"]))
        st.session_state.soil_data["ph"] = c2.number_input("Soil pH", 3.0, 10.0, float(st.session_state.soil_data["ph"]), step=0.1)
        st.session_state.soil_data["ec"] = c3.number_input("Salinity EC", 0.0, 10.0, float(st.session_state.soil_data["ec"]), step=0.1)

        n1, n2, n3 = st.columns(3)
        st.session_state.soil_data["n"] = n1.number_input("Nitrogen (N)", 0, 600, int(st.session_state.soil_data["n"]))
        st.session_state.soil_data["p"] = n2.number_input("Phosphorus (P)", 0, 200, int(st.session_state.soil_data["p"]))
        st.session_state.soil_data["k"] = n3.number_input("Potassium (K)", 0, 600, int(st.session_state.soil_data["k"]))

    sd = st.session_state.soil_data

    # --- LIVE SOIL & WATER DASHBOARD CARDS ---
    moist_status = ("🔴 చాలా పొడిగా ఉంది (Dry)", "#ffebee", "#c62828") if sd["moisture"] < 28 else (("🟢 సరైన తేమ (Optimal)", "#e8f5e9", "#1b5e20") if sd["moisture"] <= 55 else ("🔵 అధిక తేమ (Wet)", "#e3f2fd", "#01579b"))
    ph_status = ("🟡 ఆమ్లత్వం (Acidic)", "#fff8e1", "#f57f17") if sd["ph"] < 6.5 else (("🟢 సమతుల్యం (Neutral)", "#e8f5e9", "#1b5e20") if sd["ph"] <= 7.5 else ("🔴 క్షారత్వం (Alkaline)", "#ffebee", "#c62828"))
    n_status = ("🔴 తక్కువ (Low)", "#ffebee", "#c62828") if sd["n"] < 240 else ("🟢 సరిపడా (Good)", "#e8f5e9", "#1b5e20")
    pk_status = ("🟡 మధ్యస్థం (Moderate)", "#fff8e1", "#f57f17") if sd["p"] < 20 or sd["k"] < 180 else ("🟢 సరిపడా (Good)", "#e8f5e9", "#1b5e20")

    st.markdown(f"""
        <div class="metric-grid">
            <div class="metric-card" style="border-top-color: {moist_status[2]};">
                <div class="metric-label">💧 నేల తేమ (Soil Moisture)</div>
                <div class="metric-val">{sd['moisture']}%</div>
                <span class="metric-status" style="background:{moist_status[1]}; color:{moist_status[2]};">{moist_status[0]}</span>
            </div>
            <div class="metric-card" style="border-top-color: {ph_status[2]};">
                <div class="metric-label">🧪 భూమి pH & EC (Salinity)</div>
                <div class="metric-val">{sd['ph']} <span style="font-size:0.85rem; color:#555;">({sd['ec']} dS/m)</span></div>
                <span class="metric-status" style="background:{ph_status[1]}; color:{ph_status[2]};">{ph_status[0]}</span>
            </div>
            <div class="metric-card" style="border-top-color: {n_status[2]};">
                <div class="metric-label">🌿 నత్రజని (Nitrogen - N)</div>
                <div class="metric-val">{sd['n']} <span style="font-size:0.8rem;">kg/ha</span></div>
                <span class="metric-status" style="background:{n_status[1]}; color:{n_status[2]};">{n_status[0]}</span>
            </div>
            <div class="metric-card" style="border-top-color: {pk_status[2]};">
                <div class="metric-label">⚡ భాస్వరం & పొటాష్ (P / K)</div>
                <div class="metric-val">{sd['p']} / {sd['k']}</div>
                <span class="metric-status" style="background:{pk_status[1]}; color:{pk_status[2]};">{pk_status[0]}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # --- CROP & LAND DETAILS FOR WATER + FERTILIZER CALCULATION ---
    col_a, col_b = st.columns(2)
    with col_a:
        target_crop = st.selectbox(
            "పంట రకం (Select Crop)",
            ["వరి (Paddy)", "మిరప (Chili)", "పత్తి (Cotton)", "టమాటా / కూరగాయలు (Vegetables)", "మామిడి / అరటి (Orchard)", "శనగ / మొక్కజొన్న (Pulses/Maize)"]
        )
    with col_b:
        land_acres = st.number_input("భూమి విస్తీర్ణం (Acres)", min_value=0.5, max_value=100.0, value=2.0, step=0.5)

    crop_stage = st.selectbox(
        "పంట దశ (Growth Stage)",
        ["నాట్లు / విత్తిన దశ (Seedling / Early Stage)", "ఏపుగా పెరిగే దశ (Vegetative Growth)", "పూత & పిందె దశ (Flowering & Fruiting)", "కోతకు ముందు దశ (Maturity / Pre-Harvest)"]
    )

    if st.button("🧠 AI పూర్తి మట్టి, ఎరువులు & నీటి నివేదిక రూపొందించండి (Generate Full Soil & Water Report)"):
        with st.spinner("బ్లూటూత్ సెన్సార్ డేటాను AI విశ్లేషిస్తోంది... (Analyzing Soil, Water & Yield Plan...)"):
            try:
                model = genai.GenerativeModel('gemini-3.5-flash-lite')
                soil_prompt = f"""
                You are a senior Soil Scientist and Irrigation Agronomist for Andhra Pradesh (RBK - Rythu Bharosa Kendram).
                A farmer connected their Bluetooth Soil & Moisture Sensor in their field and sent these exact live readings:

                - **Crop:** {target_crop}
                - **Growth Stage:** {crop_stage}
                - **Land Size:** {land_acres} Acres
                - **Soil Moisture:** {sd['moisture']}% (Soil Temp: {sd['temp']}°C)
                - **Soil pH:** {sd['ph']}
                - **Salinity (EC):** {sd['ec']} dS/m
                - **Available Nitrogen (N):** {sd['n']} kg/ha
                - **Available Phosphorus (P):** {sd['p']} kg/ha
                - **Available Potassium (K):** {sd['k']} kg/ha

                Generate a comprehensive, practical, farmer-friendly **Soil Health, Organic Compost, Fertilizer & Irrigation Report** in **Telugu + English** tailored for **{land_acres} acres of {target_crop}**:

                1. **📊 మట్టి ఆరోగ్య సారాంశం (Soil Health Summary):** Plain-language diagnosis of soil fertility, pH balance, and root-zone condition.
                2. **💧 నీటి అవసరం & తడి ప్రణాళిక (Water Level & Irrigation Requirement):**
                   - Compare current moisture ({sd['moisture']}%) against ideal moisture for {target_crop} at {crop_stage}.
                   - Exact irrigation advice (e.g., how many hours of drip irrigation or depth of flood irrigation needed per acre right now, and when to irrigate next).
                3. **🌿 సేంద్రీయ ఎరువులు & కంపోస్ట్ (Organic Compost & Bio-Boosters):**
                   - Specific organic recommendations to boost soil microbes and yield (e.g., Vermicompost, Ghanajeevamrutham, Neem Cake, Green Manure) with exact quantities for **{land_acres} acres**.
                4. **🧪 రసాయన ఎరువుల సర్దుబాటు (Balanced Chemical Fertilizer Plan - If Needed):**
                   - Exact bags/kg of Urea, DAP/SSP, MOP, or micronutrients (Zinc/Boron) needed for **{land_acres} acres** based on the N-P-K and pH readings (avoid over-fertilizing!).
                   - If pH is high (>7.8), recommend Gypsum or organic acidifiers.
                5. **📈 దిగుబడి పెంపు చిట్కాలు (Action Plan for Higher Growth & Yield):** 3 clear steps the farmer can take this week.

                Use clear headings, bullet points, bold quantities, and emojis so a farmer can read and follow it easily on a mobile phone.
                """
                response = model.generate_content(soil_prompt)

                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.markdown(f"### 📋 AI మట్టి & నీటి సమగ్ర నివేదిక ({land_acres} Acres - {target_crop})")
                st.markdown(response.text)
                st.markdown('</div>', unsafe_allow_html=True)

                st.download_button(
                    label="📥 మట్టి & ఎరువుల నివేదికను సేవ్ చేయండి (Download Soil Report)",
                    data=response.text,
                    file_name=f"RBK_Soil_Water_Report_{target_crop.split('(')[0].strip()}.txt",
                    mime="text/plain"
                )
            except Exception as e:
                st.error(f"Error generating soil report: {e}")

# ==========================================
# TAB 2: AI CROP & AQUA DISEASE DETECTION
# ==========================================
with tab_crop:
    st.markdown("#### 📸 పంట లేదా చేపల వ్యాధి నిర్ధారణ (Leaf & Aqua Camera)")

    col1, col2 = st.columns(2)
    with col1:
        category = st.selectbox(
            "విభాగం (Category)",
            ["వరి / పత్తి / మిరప (Field Crops)", "కూరగాయలు & పండ్లు (Horticulture)", "రొయ్యలు & చేపలు (Aquaculture)", "ఇతర పంటలు (Other)"]
        )
    with col2:
        input_method = st.radio(
            "ఫోటో విధానం (Photo Source)",
            ["📁 గ్యాలరీ (Upload)", "📷 కెమెరా (Camera)"],
            horizontal=True
        )

    user_notes = st.text_input(
        "సమస్య వివరాలు (Optional Symptoms)",
        placeholder="ఉదా: ఆకులపై మచ్చలు ఉన్నాయి / Spots on leaves..."
    )

    image_source = st.camera_input("ఫోటో తీయండి (Take a photo)") if input_method == "📷 కెమెరా (Camera)" else st.file_uploader("ఫోటో ఎంచుకోండి (Choose an image)", type=["jpg", "jpeg", "png", "webp"])

    if image_source is not None:
        image = Image.open(image_source)
        st.image(image, caption="Selected Image", use_container_width=True)

        if st.button("🧠 AI వ్యాధి విశ్లేషణ ప్రారంభించండి (Diagnose Crop/Aqua)"):
            with st.spinner("AI నిపుణులు పరిశీలిస్తున్నారు..."):
                try:
                    model = genai.GenerativeModel('gemini-3.5-flash-lite')
                    prompt = f"""
                    You are an expert Agricultural and Aquaculture scientist for Andhra Pradesh, India (RBK).
                    Category: {category} | Notes: {user_notes if user_notes else "None"}
                    Respond in Telugu + English with:
                    1. Crop/Species Identified
                    2. Disease/Pest/Deficiency & Severity (Low/Medium/High)
                    3. Organic remedies first + recommended chemical treatment
                    4. RBK officer consultation advice.
                    """
                    response = model.generate_content([prompt, image])
                    st.markdown('<div class="result-box">', unsafe_allow_html=True)
                    st.markdown("### 📋 AI వ్యాధి నిర్ధారణ (Diagnosis Result)")
                    st.markdown(response.text)
                    st.markdown('</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Error: {e}")

# ==========================================
# TAB 3: GOVERNMENT SCHEMES
# ==========================================
with tab_schemes:
    st.markdown("#### 🏛️ రైతు సంక్షేమ పథకాలు (AP & Central Schemes)")
    schemes = [
        ("రైతు భరోసా / PM-KISAN పెట్టుబడి సాయం", "అర్హులైన రైతు కుటుంబాలకు నేరుగా బ్యాంక్ ఖాతాలో పెట్టుబడి సాయం.", "Direct Benefit"),
        ("సూక్ష్మ నీటిపారుదల (Micro Irrigation - Drip/Sprinkler)", "డ్రిప్ మరియు స్ప్రింక్లర్ పరికరాలపై 70% నుండి 90% వరకు రాయితీ.", "Up to 90% Subsidy"),
        ("భూసార పరీక్ష కార్డు (Soil Health Card Scheme)", "RBK కేంద్రాల ద్వారా ఉచిత మట్టి పరీక్ష మరియు ఎరువుల సిఫార్సు.", "Free Soil Test"),
        ("యంత్ర సేవా కేంద్రాలు (CHC & Drone Subsidies)", "FPOలు మరియు రైతు గ్రూపులకు డ్రోన్లు, యంత్రాలపై 40%-50% సబ్సిడీ.", "SMAM / FPO")
    ]
    for title, desc, tag in schemes:
        st.markdown(f"""
            <div class="info-card">
                <div class="card-title">{title} <span style="float:right; font-size:0.74rem; background:#e8f5e9; color:#1b5e20; padding:2px 8px; border-radius:10px;">{tag}</span></div>
                <div class="card-desc">{desc}</div>
            </div>
        """, unsafe_allow_html=True)

# ==========================================
# TAB 4: DWCRA / SHG MARKETPLACE
# ==========================================
with tab_bazar:
    st.markdown("#### 🛍️ DWCRA & FPO సేంద్రీయ బజార్ (Organic Inputs)")
    products = [
        ("🌿 జీవామృతం & ఘనజీవామృతం (Jeevamrutham)", "₹180 / 20 L", "స్థానిక మహిళా సంఘం తయారీ • నేల సారాన్ని పెంచుతుంది"),
        ("🌱 వర్మీ కంపోస్ట్ (Organic Vermicompost)", "₹350 / 50 kg", "100% స్వచ్ఛమైన సేంద్రీయ ఎరువు • దిగుబడి పెరుగుదలకు"),
        ("🐛 వేప కషాయం (Neem Bio-Pesticide)", "₹250 / 5 L", "రసాయన రహిత పురుగుమందు • అన్ని పంటలకు సురక్షితం")
    ]
    for name, price, info in products:
        st.markdown(f"""
            <div class="info-card">
                <div class="card-title">{name} <span style="float:right; color:#2e7d32;">{price}</span></div>
                <div class="card-desc">{info}</div>
            </div>
        """, unsafe_allow_html=True)
        if st.button(f"ఆర్డర్ చేయండి • {name.split('(')[0].strip()}", key=name):
            st.success("✅ మీ ఆర్డర్ స్థానిక DWCRA యూనిట్‌కు పంపబడింది!")

# ==========================================
# TAB 5: RBK OFFICER CONNECT
# ==========================================
with tab_rbk:
    st.markdown("#### 📞 స్థానిక RBK అధికారిని సంప్రదించండి")
    district = st.selectbox("జిల్లా (District)", ["బాపట్ల (Bapatla)", "గుంటూరు (Guntur)", "ప్రకాశం (Prakasam)", "కృష్ణా (Krishna)", "పశ్చిమ గోదావరి (West Godavari)"])
    mandal = st.text_input("మండలం / గ్రామం (Mandal / Village)", placeholder="ఉదా: అద్దంకి / కొటపాడు...")
    if st.button("📲 RBK అధికారికి అభ్యర్థన పంపండి"):
        st.success(f"✅ **{district} - {mandal if mandal else 'సమీప'} RBK** అధికారికి మీ మట్టి & పంట నివేదిక పంపబడింది.")
        st.info("📞 రైతు సహాయ కేంద్రం టోల్ ఫ్రీ: **155251**")
