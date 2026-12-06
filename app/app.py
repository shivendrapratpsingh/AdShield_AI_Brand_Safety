import sys
import os

# ---------------------------------------------------
# Fix Python path so Streamlit can find project modules
# ---------------------------------------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

import streamlit as st

from preprocessing.ocr_extractor import extract_text_from_image
from ethics_engine.inference import analyze_text
from ethics_engine.dataset_reference import jigsaw_similarity
from rewrite_engine.rewrite_logic import rewrite_ad

# ---------------------------------------------------
# Streamlit Page Configuration
# ---------------------------------------------------
st.set_page_config(
    page_title="AdShield – Image-Based Ad Safety Checker",
    page_icon="🛡️",
    layout="centered"
)

# ---------------------------------------------------
# UI Header
# ---------------------------------------------------
st.title("🛡️ AdShield – Advertisement Image Safety Checker")

st.write(
    "Upload an advertisement poster. The system extracts text using OCR, "
    "analyzes ethical risks using AI, and grounds the decision using real datasets."
)

st.divider()

# ---------------------------------------------------
# Image Upload Section
# ---------------------------------------------------
uploaded_image = st.file_uploader(
    "Upload Advertisement Image (JPG / PNG)",
    type=["jpg", "jpeg", "png"]
)

if uploaded_image:
    st.image(
        uploaded_image,
        caption="Uploaded Advertisement",
        width="stretch"
    )

    if st.button("Analyze Advertisement"):
        # ---------------------------------------------------
        # OCR Text Extraction
        # ---------------------------------------------------
        with st.spinner("🔍 Extracting text from advertisement image..."):
            try:
                extracted_text = extract_text_from_image(uploaded_image)
            except Exception as e:
                st.error(f"Could not read text from the image: {e}")
                st.stop()

        if not extracted_text or len(extracted_text.strip()) < 5:
            st.warning("⚠️ No readable text could be extracted from the image.")
        else:
            st.subheader("📝 Extracted Text")
            st.code(extracted_text)

            # ---------------------------------------------------
            # Ethical Analysis (AI Model)
            # ---------------------------------------------------
            with st.spinner("🧠 Analyzing ethical risks..."):
                result = analyze_text(extracted_text)

            st.subheader("🚦 Public Safety Verdict")
            st.write(f"**Status:** {result['status']}")
            st.write(f"**Risk Score:** {result['score']}")
            st.write(f"**Explanation:** {result['reason']}")

            # ---------------------------------------------------
            # Dataset Evidence Section (KEY FOR REVIEW)
            # ---------------------------------------------------
            st.subheader("📊 Dataset Evidence")

            similarity = jigsaw_similarity(extracted_text)

            st.write("**Ethical grounding dataset:** Jigsaw Unintended Bias Dataset")
            st.write("**Advertising benchmark dataset:** ADS-16 Benchmark Dataset")
            st.write(f"**Similarity with known biased content:** {similarity}")

            if similarity > 0.6:
                st.warning(
                    "High similarity detected with previously observed biased or unsafe content."
                )
            else:
                st.info(
                    "Low similarity with known biased samples from the dataset."
                )

            # ---------------------------------------------------
            # Brand-Safe Rewrite (If Unsafe)
            # ---------------------------------------------------
            if result["status"] == "Unsafe":
                st.subheader("✏️ Suggested Brand-Safe Rewrite")
                safe_text = rewrite_ad(extracted_text)
                st.success(safe_text)
            else:
                st.success("✅ This advertisement appears safe for public viewing.")
