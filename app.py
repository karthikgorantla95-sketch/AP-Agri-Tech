import streamlit as st
import google.generativeai as genai
from PIL import Image
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AP Agri-AI (RBK Sahaya)",
    page_icon="🌱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- STYLE AND UI ---
st.markdown("""
    <style>
    .main {background-color: #f5f7f8;}
    .stButton>button {width: 100%; border-radius: 20px; background-color: #2e7d32; color: white;}
    .stCameraInput>div {border-radius: 20px;}
    h1 {color: #1b5e20; text-align: center;}
    h3 {color: #333;}
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.markdown("<h1>రాష్ట్ర రైతు భరోసా కేంద్రం - AI</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: #666;'>RBK - AI Disease Assistant</h3>", unsafe_allow_html=True)

# --- API KEY SETUP (AUTOMATIC FROM STREAMLIT SECRETS) ---
API_KEY = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("⚠️ API Key not found in Streamlit Secrets. Please add GEMINI_API_KEY in your app settings.")
    st.stop()

genai.configure(api_key=API_KEY)

# --- NAVIGATION ---
option = st.selectbox(
    'మెనూ ని ఎంచుకోండి (Select Option):',
    ('వ్యాధి నిర్ధారణ (AI Disease Detection)', 'ప్రభుత్వ పథకాలు (Govt Schemes)', 'DWCRA బజార్ (SHG Marketplace)', 'RBK అధికారికి కనెక్ట్ అవ్వండి (Contact RBK)')
)

# --- FEATURE 1: AI DISEASE DETECTION ---
if option == 'వ్యాధి నిర్ధారణ (AI Disease Detection)':
    
    st.write("---")
    st.write("📸 పంట/చేపల ఫోటో తీయండి (Take a picture of the crop/fish/shrimp):")
    
    # Camera Input (also allows gallery upload on phones)
    img_file_buffer = st.camera_input("Take a photo")

    if img_file_buffer is not None:
        image = Image.open(img_file_buffer)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        st.write("🧠 AI విశ్లేషిస్తోంది... (AI Analyzing...)")
        
        # Load Gemini 2.5 Flash (Fast & Multimodal)
        model = genai.GenerativeModel('gemini-3.5-flash-lite')
        
        # Crafting the prompt for AP Context
        prompt = """
        You are an expert Agricultural and Aquaculture AI assistant tailored for Andhra Pradesh, India. 
        Look at this image of a crop or aqua farm (shrimp/fish). 
1. Identify the crop/species.
2. Identify if there is any disease, pest, or deficiency. 
3. Provide the name of the disease in English and Telugu script.
4. Provide immediate actionable remedies/remedial steps for the farmer in simple Telugu and English.
5. Mention if they should contact their local RBK (Rythu Bharosa Kendras) officer.
        Format the output clearly with emojis.
        """
        
        # Generate Response
        try:
            response = model.generate_content([prompt, image])
            st.write("---")
            st.markdown("### 📋 AI నిర్ధారణ (AI Result):")
            st.write(response.text)
        except Exception as e:
            st.error(f"Error: {e}")

# --- OTHER FEATURES (Mockups for Pitch) ---
elif option == 'ప్రభుత్వ పథకాలు (Govt Schemes)':
    st.write("---")
    st.subheader("ప్రభుత్వ పథకాలు (Active Schemes)")
    st.info("1. వైఎస్ఆర్ రైతు భరోసా (YSR Rythu Bharosa) - ₹13,500/year")
    st.info("2. పంట బీమా (Crop Insurance - PMFBY)")
    st.info("3. డ్రిప్ ఇరిగేషన్ సబ్సిడీ (90% Subsidy for SC/ST, 70% for others)")
    st.info("4. వైఎస్ఆర్ సున్నా వడ్డీ పంట రుణాలు (Zero Interest Loans)")

elif option == 'DWCRA బజార్ (SHG Marketplace)':
    st.write("---")
    st.subheader("DWCRA బజార్ (Local SHG Products)")
    st.success("🛍️ 1. సేంద్రీయ ఎరువులు (Organic Fertilizers - Prepared by Mahila SHG, Guntur)")
    st.success("🛍️ 2. జీవామృతం (Jeevamrutham - Local Village Unit)")
    st.success("🛍️ 3. పసుపు & మసాలాలు (Pure Spices - SHG Produced)")

elif option == 'RBK అధికారికి కనెక్ట్ అవ్వండి (Contact RBK)':
    st.write("---")
    st.subheader("స్థానిక RBK అధికారి (Local RBK Officer)")
    st.text_input("మీ విలేజ్ పేరు/కోడ్ ఎంటర్ చేయండి (Enter Village Name/Code):")
    if st.button("కనెక్ట్ అవ్వండి (Connect)"):
        st.success("కాలింగ్ RBK అగ్రికల్చర్ ఆఫీసర్... (Calling RBK Officer: Sri K. Venkateswara Rao, Phone: +91 9876543210)")
