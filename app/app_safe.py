import os
import sys

# 🚨 CRITICAL FIXES FOR TORCH/WINDOWS HANGS 🚨
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import streamlit as st
import pandas as pd

# Page config
st.set_page_config(
    page_title="DrugRepur AI (Safe Mode)",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🛡️ DrugRepur AI - Safe Mode")

# --- Import Guard ---
ERRORS = []

def safe_import(module_name):
    try:
        return __import__(module_name, fromlist=['*'])
    except Exception as e:
        ERRORS.append(f"Failed to import {module_name}: {e}")
        return None

# Try imports
with st.spinner("Loading modules..."):
    sys.path.append('..')
    
    # Predict
    try:
        from model.predict import (
            get_repurposing_candidates, batch_predict, compare_drugs,
            export_to_csv, export_to_excel, explain_prediction
        )
    except Exception as e:
        ERRORS.append(f"model.predict: {e}")
        get_repurposing_candidates = None

    # Clinical Trials
    try:
        from model.clinical_trials import search_clinical_trials, get_trial_status_emoji
    except Exception as e:
        ERRORS.append(f"model.clinical_trials: {e}")

    # Side Effects
    try:
        from model.side_effects import get_side_effects, get_safety_rating
    except Exception as e:
        ERRORS.append(f"model.side_effects: {e}")

    # Drug Interactions
    try:
        from model.drug_interactions import get_all_interactions
    except Exception as e:
        ERRORS.append(f"model.drug_interactions: {e}")

    # Auth
    try:
        from model.auth import login_user, register_user, init_auth
    except Exception as e:
        ERRORS.append(f"model.auth: {e}")
        init_auth = lambda: None
        st.session_state.user = None # Dummy

    # User Data
    try:
        from model.user_data import (
            add_to_history, get_user_history, 
            add_favorite, remove_favorite, get_user_favorites
        )
    except Exception as e:
        ERRORS.append(f"model.user_data: {e}")

    # Molecular Info
    try:
        from model.molecular_info import get_molecular_info
    except Exception as e:
        ERRORS.append(f"model.molecular_info: {e}")


# --- Display Errors or Main App ---

if ERRORS:
    st.error("❌ Startup Errors Detected")
    for err in ERRORS:
        st.warning(err)
    
    st.info("The app has loaded in Safe Mode. Some features are disabled.")

# Minimal UI if critical imports failed
if not get_repurposing_candidates:
    st.warning("⚠️ Core prediction module failed to load. Cannot run predictions.")
else:
    st.success("✅ Core modules loaded successfully")
    
    # Simple Interface for testing
    drug_name = st.text_input("Test Drug Name", "Metformin")
    if st.button("Test Prediction"):
        data, err = get_repurposing_candidates(drug_name)
        if err:
            st.error(err)
        else:
            st.dataframe(data)

st.markdown("---")
st.caption("Running in Safe Mode (app_safe.py)")
