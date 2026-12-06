import sys
import os

# ---------------------------------------------------
# Fix Python path so Streamlit can find project modules
# ---------------------------------------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

import streamlit as st

from pipeline import REVIEW, SAFE, UNSAFE, analyze_ad_text, analyze_image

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
    "Upload an advertisement poster or paste its text. AdShield reads the text, "
    "checks it for harmful language and bias with AI, screens it against ASCI "
    "advertising rules for misleading claims, and suggests a brand-safe rewrite."
)

st.divider()


def show_result(result):
    if result.get("error"):
        st.warning(f"⚠️ {result['error']}.")
        return

    st.subheader("📝 Extracted Text")
    st.code(result["text"])

    # ---------------------------------------------------
    # Overall verdict
    # ---------------------------------------------------
    st.subheader("🚦 Public Safety Verdict")
    box = {SAFE: st.success, REVIEW: st.warning, UNSAFE: st.error}[result["status"]]
    box(f"**{result['status']}**\n\n" + "\n".join(f"- {r}" for r in result["reasons"]))

    tox = result["toxicity"]
    col1, col2, col3 = st.columns(3)
    col1.metric("AI harm score", tox["score"])
    col2.metric("ASCI issues", len([v for v in result["violations"] if v["severity"] != "low"]))
    col3.metric("Jigsaw similarity", result["similarity"])

    if result["bias"]["biased"]:
        groups = ", ".join(result["bias"]["groups"]) or "an identity group"
        st.error(f"Bias: identity-attack score {result['bias']['identity_attack']} targeting {groups}.")

    # ---------------------------------------------------
    # ASCI compliance
    # ---------------------------------------------------
    st.subheader("⚖️ ASCI Advertising Code Check")
    if not result["violations"]:
        st.success("No misleading or non-compliant claims found.")
    for v in result["violations"]:
        icon = {"high": "🔴", "medium": "🟠", "low": "🔵"}[v["severity"]]
        with st.expander(f"{icon} {v['title']} — {v['severity'].upper()}", expanded=v["severity"] == "high"):
            st.write("**Found:** " + ", ".join(f"“{m}”" for m in v["matches"]))
            st.write(f"**Why it matters:** {v['explanation']}")
            st.write(f"**Rule:** {v['asci_reference']}")
            st.write(f"**How to fix:** {v['suggestion']}")

    # ---------------------------------------------------
    # Brand fit
    # ---------------------------------------------------
    if result["brand_issues"]:
        st.subheader("🎨 Brand Fit")
        for issue in result["brand_issues"]:
            st.write(f"- {issue}")

    # ---------------------------------------------------
    # Dataset Evidence Section
    # ---------------------------------------------------
    st.subheader("📊 Dataset Evidence")
    st.write("**Ethical grounding dataset:** Jigsaw Unintended Bias Dataset")
    st.write("**Advertising benchmark dataset:** ADS-16 Benchmark Dataset")
    st.write(f"**Closest match with Jigsaw online comments:** {result['similarity']}")
    if result["similarity"] > 0.6:
        st.warning("The wording closely resembles comments in the Jigsaw toxicity dataset.")
    else:
        st.info("The wording is not close to any comment in the Jigsaw sample.")

    # ---------------------------------------------------
    # Brand-Safe Rewrite
    # ---------------------------------------------------
    if result["rewrite"] is not None:
        st.subheader("✏️ Suggested Brand-Safe Rewrite")
        if result["rewrite"]:
            st.success(result["rewrite"])
            if result["rewrite_violations"]:
                left = ", ".join(v["title"] for v in result["rewrite_violations"])
                st.info(f"Still needs a human edit for: {left}")
            else:
                st.caption("The rewrite passes the ASCI rule check.")
        else:
            st.error("Nothing usable remains after removing harmful content; this ad needs a full human rewrite.")
    else:
        st.success("✅ This advertisement appears safe for public viewing.")


tab_image, tab_text = st.tabs(["🖼️ Ad image", "⌨️ Ad text"])

# ---------------------------------------------------
# Image Upload Section
# ---------------------------------------------------
with tab_image:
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
            with st.spinner("🔍 Reading the poster and analysing it..."):
                try:
                    result = analyze_image(uploaded_image)
                except Exception as e:
                    st.error(f"Could not read text from the image: {e}")
                    st.stop()
            show_result(result)

# ---------------------------------------------------
# Text Input Section
# ---------------------------------------------------
with tab_text:
    ad_text = st.text_area("Paste the advertisement copy", height=120)
    if st.button("Analyze Text") and ad_text.strip():
        with st.spinner("🧠 Analysing..."):
            result = analyze_ad_text(ad_text)
        show_result(result)
