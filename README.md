# 🛡️ PolyGuard — Prescription Interaction & Safety Scanner

A Python-based healthcare prototype that scans medical prescriptions using Optical Character Recognition (OCR) to automatically detect potential **drug-to-drug** and **drug-to-food** interactions.

## Key Features
* **Automated Prescription OCR:** Extracts medication names directly from uploaded prescription images (`JPG`/`PNG`) using EasyOCR.
* **Drug-to-Drug Interaction Alerts:** Cross-references detected medications against clinical interaction rules and highlights severity risks.
* **Dietary & Food Precautions:** Flags foods and beverages to avoid along with timing recommendations for each prescribed medicine.
* **Interactive Web App:** Clean Streamlit interface for instant prescription uploads and safety analysis.

## Tech Stack
* **Language:** Python
* **OCR Engine:** EasyOCR
* **Data Processing:** Pandas, Regex
* **Web UI:** Streamlit
## How to Run Locally
1. **Install dependencies:** Run `pip install streamlit easyocr pandas pillow numpy` in your terminal.
2. **Start the app:** Double-click `Launch_PolyGuard.bat` on Windows (or run `python -m streamlit run app.py`).
3. **Test it out:** Upload the included `test_rx.png` sample prescription in the browser to scan it.
