import os

# 🚨 CRITICAL FIXES FOR TORCH/WINDOWS HANGS 🚨
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import streamlit as st

st.set_page_config(page_title="DrugRepur AI Lite", page_icon="🧪")

st.title("✅ SUCCESS! App is Running")
st.success("Streamlit is working correctly.")

st.info("Now attempting to load Torch...")
try:
    import torch
    st.success(f"Torch loaded successfully! Version: {torch.__version__}")
except Exception as e:
    st.error(f"Torch failed to load: {e}")

st.info("Now attempting to load Database...")
try:
    from model.database import init_db
    st.success("Database module loaded.")
except Exception as e:
    st.error(f"Database module failed: {e}")
