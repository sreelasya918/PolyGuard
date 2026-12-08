import streamlit as st
import easyocr
import pandas as pd
import re
import numpy as np
from PIL import Image

# Set up the web page layout
st.set_page_config(page_title="PolyGuard", page_icon="🛡️", layout="centered")

# --- CACHE DATA & MODELS FOR SPEED ---
@st.cache_data
def load_data():
    meds = pd.read_csv('medicines.csv')
    interactions = pd.read_csv('interactions.csv')
    food = pd.read_csv('food.csv')
    
    # Strip hidden spaces
    meds.columns = meds.columns.str.strip()
    interactions.columns = interactions.columns.str.strip()
    food.columns = food.columns.str.strip()
    return meds, interactions, food

@st.cache_resource
def load_ocr():
    return easyocr.Reader(['en'], gpu=False)

# Load resources
meds_df, interactions_df, food_df = load_data()
reader = load_ocr()

# --- APP HEADER ---
st.title("🛡️ PolyGuard")
st.subheader("Prescription Interaction & Safety Scanner")
st.write("Upload a prescription to automatically detect drug-to-drug and drug-to-food interactions.")

# --- FILE UPLOADER ---
uploaded_file = st.file_uploader("Upload Prescription Image (JPG/PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Prescription", use_column_width=True)
    
    if st.button("⚡ Analyze Prescription"):
        with st.spinner("Scanning document..."):
            
            # Convert image for EasyOCR
            img_array = np.array(image)
            ocr_results = reader.readtext(img_array)
            
            # Extract and clean text
            extracted_text = [text.strip() for (_, text, prob) in ocr_results if prob > 0.3]
            full_text_blob = " ".join(extracted_text).lower()
            full_text_blob = re.sub(r'[^a-z0-9\s]', ' ', full_text_blob)
            
            # Detect Medicines
            detected_medicines = []
            known_medicines = set()
            for col in meds_df.columns:
                known_medicines.update(meds_df[col].dropna().astype(str).str.strip().str.lower().unique())

            for med in known_medicines:
                if re.search(r'\b' + re.escape(med) + r'\b', full_text_blob):
                    detected_medicines.append(med.title())

            detected_medicines = list(dict.fromkeys(detected_medicines))
            
            # --- DISPLAY RESULTS ---
            st.markdown("---")
            if not detected_medicines:
                st.error("No known medicines detected in the image.")
            else:
                st.success(f"**Medicines Identified:** {', '.join(detected_medicines)}")
                
                # Check Interactions
                st.subheader("🚨 Drug Interactions")
                interaction_found = False
                
                for i in range(len(detected_medicines)):
                    for j in range(i + 1, len(detected_medicines)):
                        drug1 = detected_medicines[i].lower()
                        drug2 = detected_medicines[j].lower()

                        matches = interactions_df[
                            ((interactions_df['Drug1'].astype(str).str.strip().str.lower() == drug1) & 
                             (interactions_df['Drug2'].astype(str).str.strip().str.lower() == drug2)) |
                            ((interactions_df['Drug1'].astype(str).str.strip().str.lower() == drug2) & 
                             (interactions_df['Drug2'].astype(str).str.strip().str.lower() == drug1))
                        ]

                        for _, row in matches.iterrows():
                            interaction_found = True
                            severity = row.get('Severity', row.get('Risk', 'Warning'))
                            warning = row.get('Clinical Warning', row.get('Risk', 'Potential interaction found.'))
                            st.error(f"**[{str(severity).upper()} RISK] {row['Drug1']} + {row['Drug2']}**  \n{warning}")
                
                if not interaction_found:
                    st.info("No severe drug-to-drug interactions detected.")
                
                # Check Food
                st.subheader("🥗 Dietary Precautions")
                food_found = False
                
                for med in detected_medicines:
                    matches = food_df[food_df['Medicine'].astype(str).str.strip().str.lower() == med.lower()]
                    for _, row in matches.iterrows():
                        food_found = True
                        st.warning(f"**[{med}]** Avoid/Caution: {row['Avoid']}  \n*Recommendation:* {row['Timing Recommendation']}  \n*Severity:* {row['Severity']}")
                
                if not food_found:
                    st.info("No specific food interactions detected for these medications.")