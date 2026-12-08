import os
import easyocr

image_path = 'sample_prescriptions/test_rx.png'

# Check if file exists before running OCR
if not os.path.exists(image_path):
    print(f"❌ Could not find file at: {os.path.abspath(image_path)}")
    print("\nFiles actually found in 'sample_prescriptions/' folder:")
    if os.path.exists('sample_prescriptions'):
        print(os.listdir('sample_prescriptions'))
    else:
        print("❌ 'sample_prescriptions' folder does not exist!")
else:
    print("Initializing OCR Reader...")
    reader = easyocr.Reader(['en'], gpu=False)

    print("Scanning prescription image...")
    results = reader.readtext(image_path)

    print("\n--- RAW EXTRACTED TEXT ---")
    for (bbox, text, prob) in results:
        if prob > 0.3:
            print(f"- {text}")