import streamlit as st
import pandas as pd
import pytesseract
import cv2
import numpy as np
from PIL import Image
import io

# ===== SET TESSERACT PATH (ONLY FOR WINDOWS USERS) =====
# Uncomment baris di bawah jika Tesseract terinstall di lokasi default:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

st.title("📄 OCR Inventory Table")
st.write("Upload gambar → OCR otomatis → Convert → Download Excel")

uploaded_file = st.file_uploader("Upload gambar tabel", type=["jpg", "jpeg", "png"])


# === PREPROCESS GUNS TO IMPROVE RESULT ===
def preprocess_image(image):
    img = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Remove noise
    blur = cv2.GaussianBlur(gray, (3,3), 0)

    # Threshold (black text → white background)
    thresh = cv2.threshold(
        blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    return thresh


# === EXTRACT RAW TEXT ===
def run_ocr(image):
    text = pytesseract.image_to_string(image, lang="eng")
    return text


# === PARSE OCR TEXT INTO A TABLE-LIKE LIST ===
def parse_lines(text):
    lines = text.split("\n")
    clean = [l.strip() for l in lines if l.strip()]
    return clean


# === CONVERT TO DATAFRAME ===
def to_dataframe(lines):
    df = pd.DataFrame({"OCR Text Line": lines})
    return df


# === STREAMLIT WORKFLOW ===
if uploaded_file:

    st.subheader("📸 Gambar yang diupload")
    img = Image.open(uploaded_file)
    st.image(img, use_column_width=True)

    # ---- PREPROCESS ----
    processed = preprocess_image(img)

    st.subheader("🔧 Preprocessed Image (for better OCR)")
    st.image(processed, use_column_width=True)

    # ---- OCR ----
    raw_text = run_ocr(processed)

    st.subheader("📌 Hasil OCR (Raw Text)")
    st.text(raw_text)

    # ---- PARSE ----
    parsed_lines = parse_lines(raw_text)
    df = to_dataframe(parsed_lines)

    st.subheader("📊 Tabel Hasil OCR")
    st.dataframe(df)

    # ---- EXCEL EXPORT ----
    output = io.BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    excel_bytes = output.getvalue()

    st.download_button(
        label="📥 Download Excel",
        data=excel_bytes,
        file_name="hasil_inventory_ocr.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

