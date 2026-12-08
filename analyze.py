import easyocr
import pandas as pd
import re

# 1. Load Datasets and Clean Column Headers
print("Loading datasets...")
meds_df = pd.read_csv('medicines.csv')
interactions_df = pd.read_csv('interactions.csv')
food_df = pd.read_csv('food.csv')

# Strip any accidental hidden spaces from CSV column names
meds_df.columns = meds_df.columns.str.strip()
interactions_df.columns = interactions_df.columns.str.strip()
food_df.columns = food_df.columns.str.strip()

# 2. Run EasyOCR
print("Scanning prescription...")
reader = easyocr.Reader(['en'], gpu=False)
ocr_results = reader.readtext('sample_prescriptions/test_rx.png')

# Extract raw text lines
extracted_text = [text.strip() for (_, text, prob) in ocr_results if prob > 0.3]
full_text_blob = " ".join(extracted_text).lower()

# Clean special characters (replaces symbols like '_' with a space so 'aspirin_' becomes 'aspirin')
full_text_blob = re.sub(r'[^a-z0-9\s]', ' ', full_text_blob)

# 3. Detect Medicines from OCR Output
detected_medicines = []
known_medicines = set()

for col in meds_df.columns:
    known_medicines.update(meds_df[col].dropna().astype(str).str.strip().str.lower().unique())

for med in known_medicines:
    if re.search(r'\b' + re.escape(med) + r'\b', full_text_blob):
        detected_medicines.append(med.title())

detected_medicines = list(dict.fromkeys(detected_medicines))
print(f"\n✅ Identified Medicines: {detected_medicines}\n")

# 4. Check for Drug-to-Drug Interactions
print("--- 🚨 DRUG INTERACTION WARNINGS ---")
flagged_interactions = []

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
            flagged_interactions.append(row)
            severity = row.get('Severity', row.get('Risk', 'Warning'))
            warning = row.get('Clinical Warning', row.get('Risk', 'Potential interaction found.'))
            print(f"⚠️ [{str(severity).upper()} RISK] {row['Drug1']} + {row['Drug2']}")
            print(f"   Warning: {warning}\n")

if not flagged_interactions:
    print("No severe drug-to-drug interactions detected.\n")

# 5. Check for Dietary / Food Precautions (Using your exact food.csv columns)
print("--- 🥗 FOOD & DIETARY PRECAUTIONS ---")
flagged_food = []

for med in detected_medicines:
    med_lower = med.lower()
    
    # Filter matching medicine in food.csv
    matches = food_df[food_df['Medicine'].astype(str).str.strip().str.lower() == med_lower]

    for _, row in matches.iterrows():
        flagged_food.append(row)
        print(f"ℹ️ [{med}] Avoid/Caution: {row['Avoid']}")
        print(f"   Recommendation: {row['Timing Recommendation']}")
        print(f"   Severity: {row['Severity']}\n")

if not flagged_food:
    print("No food interactions detected for these medications.\n")