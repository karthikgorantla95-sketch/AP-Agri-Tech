import streamlit as st
import google.generativeai as genai
from PIL import Image
import time

# --- 1. PAGE CONFIGURATION & MOBILE UI ---
st.set_page_config(
    page_title="AP Agri-Tech (RBK-AI)",
    page_icon="🌱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom CSS for Mobile-First Styling
st.markdown("""
    <style>
    .main {background-color: #F4F6F8;}
    .stButton>button {width: 100%; border-radius: 25px; background-color: #2E7D32; color: white; font-size: 16px; font-weight: bold; height: 50px;}
    .stButton>button:hover {background-color: #1B5E20; color: white;}
    .stCameraInput>div {border-radius: 20px;}
    .stSelectbox>div {border-radius: 15px;}
    .success-box {background-color: #E8F5E9; padding: 20px; border-radius: 15px; border-left: 5px solid #2E7D32;}
    .warning-box {background-color: #FFFDE7; padding: 20px; border-radius: 15px; border-left: 5px solid #FBC02D;}
    .menu-header {text-align: center; color: #1B5E20; font-family: 'Arial', sans-serif;}
    </style>
    """, unsafe_allow_html=True)

# --- 2. STATE MANAGEMENT (App Memory) ---
if 'page' not in st.session_state:
    st.session_state.page = "AI Diagnostics"
if 'detected_issue' not in st.session_state:
    st.session_state.detected_issue = None
if 'recommended_product' not in st.session_state:
    st.session_state.recommended_product = None

# --- 3. API KEY SETUP ---
st.sidebar.title("Settings / సెట్టింగులు")
API_KEY = st.sidebar.text_input("Enter Gemini API Key", type="password")

if not API_KEY:
    st.markdown("<h1 class='menu-header'>రాష్ట్ర రైతు భరోసా కేంద్రం - AI</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Andhra Pradesh Agri-Tech Platform</h3>", unsafe_allow_html=True)
    st.warning("⚠️ Please enter your Gemini API Key in the sidebar to activate the system. (మీ జెమిని API కీని సైడ్‌బార్‌లో నమోదు చేయండి.)")
    st.stop()

genai.configure(api_key=API_KEY)

# --- 4. NAVIGATION FUNCTION ---
def nav_to(page_name):
    st.session_state.page = page_name

# --- 5. MAIN MENU (Bottom-Style Tabs for Mobile) ---
columns = st.columns(4)
with columns[0]:
    if st.button("AI గార్డ్ 🏥"): nav_to("AI Diagnostics")
with columns[1]:
    if st.button("డ్రోన్స్ 🛸"): nav_to("Drone Booking")
with columns[2]:
    if st.button("దుకాణం 🛍️"): nav_to("Input Store")
with columns[3]:
    if st.button("సహాయం ℹ️"): nav_to("Govt Help")

st.markdown("---")

# =====================================================================
# --- PAGE 1: AI DIAGNOSTICS & Camera ---
# =====================================================================
if st.session_state.page == "AI Diagnostics":
    st.markdown("<h3 class='menu-header'>AI వ్యాధి నిర్ధారణ (AI Diagnostics)</h3>", unsafe_allow_html=True)
    st.write("📸 పంట/చేపల ఫోటో తీయండి (Take a photo of the crop, fish, or shrimp):")
    
    img_buffer = st.camera_input("Take Picture")

    if img_buffer is not None:
        image = Image.open(img_buffer)
        st.image(image, caption="Uploaded Sample", use_column_width=True)
        
        with st.spinner('🧠 AI analyzing the crop/aqua issue...'):
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = """
            You are an AI expert in Agriculture and Aquaculture for Andhra Pradesh (RBK-AI System). 
            Look at this image. 
            1. Identify the crop/fish/shrimp.
            2. Diagnose the disease, pest, or deficiency. Give it a clear name in English and Telugu.
            3. Provide 3 actionable treatment steps in simple Telugu and English.
            4. Recommend the EXACT type of Fertilizer, Pesticide, or Aqua-chemical needed.
            5. State if Drone Spraying is required (Yes/No).
            Format the answer strictly like this:
            🌱 CROP IDENTIFIED: [Name]
            🛑 ISSUE DETECTED: [Name in English & Telugu]
            💊 TREATMENT STEPS: [Steps in Telugu & English]
            🛒 RECOMMENDED PRODUCT: [Exact Product Name to buy]
            🛸 DRONE SPRAYING RECOMMENDED: [Yes/No]
            """
            
            try:
                response = model.generate_content([prompt, image])
                result_text = response.text
                
                st.markdown("<div class='success-box'>", unsafe_allow_html=True)
                st.markdown("### 📋 AI Result:")
                st.write(result_text)
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Extract Info for Workflow Integration
                if "DRONE SPRAYING RECOMMENDED: Yes" in result_text or "Yes" in result_text.split("DRONE SPRAYING RECOMMENDED:")[-1]:
                    st.session_state.detected_issue = "Drone Spraying Required"
                    st.session_state.recommended_action = "Drone Booking"
                
                if "RECOMMENDED PRODUCT:" in result_text:
                    prod = result_text.split("RECOMMENDED PRODUCT:")[-1].split("\n")[0].strip()
                    st.session_state.recommended_product = prod
                
                # Integrated Actions Buttons
                st.write("---")
                st.subheader("🛠️ తక్షణ చర్యలు (Immediate Actions):")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🛸 బుక్ డ్రోన్ స్పేయింగ్ (Book Drone)"):
                        nav_to("Drone Booking")
                with col2:
                    if st.button("🛍️ మందులు ఆర్డర్ చేయండి (Order Inputs)"):
                        nav_to("Input Store")
                        
            except Exception as e:
                st.error(f"AI Error: {e}. Please ensure your API Key is correct.")

# =====================================================================
# --- PAGE 2: DRONE & MACHINERY BOOKING ---
# =====================================================================
elif st.session_state.page == "Drone Booking":
    st.markdown("<h3 class='menu-header'>డ్రోన్ & యంత్రాల బుకింగ్ (Machinery Booking)</h3>", unsafe_allow_html=True)
    
    if st.session_state.detected_issue == "Drone Spraying Required":
        st.markdown(f"<div class='warning-box'>🔔 **AI Alert:** AI has recommended Drone Spraying for your crop issue.</div>", unsafe_allow_html=True)
        st.write("---")

    st.write("✈️ **సరివీస్ ని ఎంచుకోండి (Select Service):**")
    service_type = st.selectbox("Service Type", ["Drone Pesticide Spraying (డ్రోన్ స్ప్రేయింగ్)", "Drone Liquid Fertilization (ఎరువుల స్ప్రేయింగ్)", "Tractor & Laser Land Leveler", "Harvester (కోత యంత్రాలు)"])
    
    acres = st.number_input("ఎన్ని ఎకరాలు? (Number of Acres)", min_value=1, max_value=100, value=1)
    date = st.date_input("తేదీ (Select Date)")
    
    st.write("🚜 **లభ్యత ఉన్న థర్డ్-పార్టీ సెంటర్లు (Available Providers near your RBK):**")
    provider = st.radio("Select Provider", [
        "AP FPO Custom Hiring Centre (Govt Subsidized - ₹500/Acre)",
        "DWCRA Mahila Drone Services (Local SHG - ₹600/Acre)",
        "Garuda Agri-Tech Private Operators (Express Service - ₹800/Acre)"
    ])
    
    cost_per_acre = 500 if "FPO" in provider else (600 if "DWCRA" in provider else 800)
    total_cost = cost_per_acre * acres
    
    st.markdown(f"### 💰 మొత్తం బిల్లు (Total Cost): ₹{total_cost}")
    
    if st.button("Confirm Booking (బుకింగ్ ఖరారు చేయండి)"):
        with st.spinner('Booking...'):
            time.sleep(2)
            st.success(f"🎉 విజయవంతంగా బుక్ చేయబడింది! (Booking Successful!) \nYour Booking ID: AP-CHC-{int(time.time())}. \nProvider will contact you shortly.")
            st.session_state.detected_issue = None # Reset

# =====================================================================
# --- PAGE 3: INPUT & FERTILIZER STORE ---
# =====================================================================
elif st.session_state.page == "Input Store":
    st.markdown("<h3 class='menu-header'>ఎరువులు & మందుల దుకాణం (Fertilizer Store)</h3>", unsafe_allow_html=True)
    
    if st.session_state.recommended_product:
        st.markdown(f"<div class='warning-box'>🔔 **AI Recommended Product:** {st.session_state.recommended_product}</div>", unsafe_allow_html=True)
        st.write("---")
        
    st.write("🛒 **కావలసినవి ఎంచుకోండి (Select Products):**")
    
    # Mock Products tailored to AP
    products = [
        {"name": "Bio-Pesticide (Azadirachtin) - DWCRA SHG", "price": "₹350/Litre", "img": "🧴"},
        {"name": "Organic Fertilizer (Jeevamrutham) - Local", "price": "₹150/5 Litres", "img": "🪴"},
        {"name": "NPK 19:19:19 Soluble Fertilizer", "price": "₹200/Kg", "img": "🎒"},
        {"name": "Shrimp/Fish Aqua Feed Probiotics", "price": "₹850/Bag", "img": "🦐"},
        {"name": "Neem Cake (వేప పిండి)", "price": "₹400/50Kg", "img": "🌳"}
    ]
    
    selected_prods = []
    for prod in products:
        col1, col2, col3 = st.columns([1, 4, 2])
        with col1:
            st.write(prod["img"])
        with col2:
            st.write(f"**{prod['name']}** \n{prod['price']}")
        with col3:
            if st.checkbox("Add", key=prod["name"]):
                selected_prods.append(prod["name"])
        st.markdown("---")
        
    st.write("📍 **డెలివరీ పాయింట్ (Delivery Point):**")
    delivery = st.radio("Select Delivery Mode", ["Deliver to my Local RBK (ఉచితంగా RBK కి డెలివరీ)", "Home Delivery (ఇంటి వద్దకు డెలివరీ - ₹50 extra)"])
    
    if st.button("ఆర్డర్ చేయండి (Place Order)"):
        if not selected_prods:
            st.error("దయచేసి కనీసం ఒక ఉత్పత్తిని ఎంచుకోండి. (Please select at least one product.)")
        else:
            with st.spinner('Placing Order...'):
                time.sleep(2)
                st.success(f"🎉 ఆర్డర్ విజయవంతమైంది! (Order Placed!) \nItems: {', '.join(selected_prods)} \nMode: {delivery}. \nCollect from RBK in 24 hours.")
                st.session_state.recommended_product = None # Reset

# =====================================================================
# --- PAGE 4: GOVT HELP & COE ---
# =====================================================================
elif st.session_state.page == "Govt Help":
    st.markdown("<h3 class='menu-header'>ప్రభుత్వ పథకాలు & సహాయం (Govt Schemes)</h3>", unsafe_allow_html=True)
    
    st.markdown("""
    ### 🏛️ ఆంధ్రప్రదేశ్ ప్రభుత్వ పథకాలు (AP Govt Schemes):
    * **YSR రైతు భరోసా (YSR Rythu Bharosa):** ₹13,500 yearly assistance for farmers.
    * **వైఎస్ఆర్ సున్నా వడ్డీ పంట రుణాలు:** Zero interest crop loans up to ₹1 Lakh.
    * **వైఎస్ఆర్ ఉచిత పంటల బీమా:** Free crop insurance for registered farmers.
    
    ### 🔬 ఇండో-ఇజ్రాయెల్ సెంటర్స్ ఆఫ్ ఎక్సలెన్స్ (Centers of Excellence):
    * **CoE for Vegetables:** Kuppam, Chittoor District.
    * **CoE for Mangoes:** Tirupati.
    * *Tip:* Contact your local RBK Officer to attend free training sessions at these CoEs.
    
    ### 📞 అత్యవసర నంబర్లు (Emergency Contacts):
    * **RBK Toll-Free Number:** 155251
    * **Agri Officer (Local):** +91 98765 43210
    """)
