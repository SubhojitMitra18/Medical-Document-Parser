"""
frontend.py

Streamlit web UI for uploading PDFs, extracting medical data using spaCy + regex,
and saving results into a local MySQL database.
"""

import streamlit as st
import pandas as pd
import os
import subprocess
import sys
import db
from extractor import extract_fields_from_file
import spacy

# -------------------------------
# Streamlit Page Setup
# -------------------------------
st.set_page_config(page_title="Medical Report Extractor", layout="wide")
st.title("📄 Medical Report Extractor (spaCy + Streamlit + MySQL)")

# -------------------------------
# Sidebar - Settings
# -------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Multi-model spaCy dropdown
    available_models = ["en_core_web_sm", "en_core_web_md", "en_core_web_lg"]
    model_name = st.selectbox("Select spaCy Model", available_models, index=0)
    
    # Database save option
    save_to_db = st.checkbox("Save results to MySQL Database", value=True)

# -------------------------------
# Function: Install spaCy model if missing
# -------------------------------
def install_spacy_model(model):
    try:
        spacy.load(model)
    except OSError:
        st.warning(f"Model '{model}' not found. Installing now...")
        subprocess.check_call([sys.executable, "-m", "spacy", "download", model])
        st.success(f"Model '{model}' installed successfully!")

install_spacy_model(model_name)
nlp = spacy.load(model_name)
st.info(f"Loaded spaCy model: {model_name}")

# -------------------------------
# File Upload
# -------------------------------
uploaded_files = st.file_uploader(
    "📤 Upload PDF Medical Reports",
    type=["pdf"],
    accept_multiple_files=True
)

# -------------------------------
# Initialize Database
# -------------------------------
if st.button("Initialize Database"):
    try:
        db.init_db()
        st.success("✅ Database initialized successfully.")
    except Exception as e:
        st.error(f"❌ Database initialization failed: {e}")

# -------------------------------
# Process Uploaded PDFs
# -------------------------------
if uploaded_files:
    results = []

    for uploaded_file in uploaded_files:
        st.info(f"Processing {uploaded_file.name}...")
        with st.spinner("Extracting data..."):
            # Temporary file path
            temp_dir = "temp_uploads"
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, uploaded_file.name)
            
            # Save uploaded PDF temporarily
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())
            
            try:
                # Extract data using NLP + regex
                report = extract_fields_from_file(temp_path, nlp)
                report["Source File"] = uploaded_file.name
                results.append(report)

                # Save to database if enabled
                if save_to_db:
                    db.init_db()
                    saved = db.save_report_to_db(report)
                    st.success(f"✅ Saved to MySQL (Record ID: {saved.id})")

            except Exception as e:
                st.error(f"❌ Error processing {uploaded_file.name}: {e}")

    # -------------------------------
    # Display Results
    # -------------------------------
    if results:
        df = pd.DataFrame(results)
        st.subheader("📋 Extracted Data")
        st.dataframe(df)

        # CSV Download
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download CSV",
            data=csv_bytes,
            file_name="extracted_reports.csv",
            mime="text/csv"
        )

        # Gender Distribution Chart
        if "Sex" in df.columns:
            st.subheader("📊 Gender Distribution")
            gender_counts = df["Sex"].fillna("N/A").value_counts()
            st.bar_chart(gender_counts)

st.markdown("---")
st.caption("🧠 Built with Streamlit + spaCy + SQLAlchemy (MySQL)")
