import os
import sys
import json
import asyncio
import pandas as pd
import streamlit as st
from playwright.sync_api import sync_playwright

# Fix for running Playwright inside Streamlit on Windows
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from modules.database import init_db, save_healing_logs, fetch_all_healing_logs
from modules.test_generator import AITestGenerator
from modules.self_healing import SelfHealingDriver
from modules.risk_predictor import predict_risk

# Initialize SQLite database
init_db()

st.set_page_config(page_title="AI Smart Testing Platform", page_icon="🤖", layout="wide")

st.title("🤖 AI Smart Testing Platform")
st.markdown("Automated **Test Generation**, **Self-Healing UI Execution**, and **Predictive Risk Analysis**.")

# Load default sample requirements if available
req_path = os.path.join("data", "sample_requirements.txt")
default_reqs = ""
if os.path.exists(req_path):
    with open(req_path, "r") as f:
        default_reqs = f.read()

tab1, tab2, tab3 = st.tabs([
    "🧪 1. AI Test Generator", 
    "🛠️ 2. Self-Healing Automation", 
    "📊 3. Predictive Risk Analyzer"
])

# --- TAB 1: TEST GENERATOR ---
with tab1:
    st.subheader("Generate Structured Test Cases from Requirements")
    req_input = st.text_area("Software Requirements:", value=default_reqs, height=160)
    
    if st.button("🚀 Generate Test Cases", key="gen_btn"):
        with st.spinner("Analyzing requirements and generating test cases..."):
            generator = AITestGenerator()
            result = generator.generate_test_cases(req_input)
            
            if "error" in result:
                st.error(result["error"])
            else:
                st.success(f"Generated Test Suite for: **{result.get('feature', 'Application')}**")
                for tc in result.get("test_cases", []):
                    with st.expander(f"{tc['id']}: {tc['title']} ({tc['type']})"):
                        st.markdown("**Steps:**")
                        for idx, step in enumerate(tc.get("steps", []), 1):
                            st.write(f"{idx}. {step}")
                        st.markdown(f"**Expected Result:** {tc.get('expected_result')}")
                
                # JSON Download Button
                st.download_button(
                    label="📥 Download Test Suite (JSON)",
                    data=json.dumps(result, indent=2),
                    file_name="generated_test_cases.json",
                    mime="application/json"
                )

# --- TAB 2: SELF-HEALING ENGINE ---
with tab2:
    st.subheader("Live Self-Healing Playwright Execution")
    st.write("Simulates a broken primary selector (`button#submit-broken`) and automatically heals using fallback locators.")
    
    col1, col2 = st.columns(2)
    with col1:
        target_url = st.text_input("Target URL:", "https://practicetestautomation.com/practice-test-login/")
        broken_sel = st.text_input("Primary Selector (Intentionally Broken):", "button#submit-broken")
    with col2:
        fallbacks_input = st.text_input("Fallback Locators (comma-separated):", "button#submit, text='Submit'")
        headless_mode = st.checkbox("Run Headless (Background)", value=False)

    if st.button("🛠️ Run Self-Healing Test", key="heal_btn"):
        fallback_list = [x.strip() for x in fallbacks_input.split(",") if x.strip()]
        with st.spinner("Launching browser and executing test with SelfHealingDriver..."):
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=headless_mode)
                    page = browser.new_page()
                    page.goto(target_url)
                    
                    driver = SelfHealingDriver(page)
                    driver.fill("input#username", "student", fallbacks=["input[name='username']"])
                    driver.fill("input#password", "Password123", fallbacks=["input[name='password']"])
                    driver.click(primary_selector=broken_sel, fallbacks=fallback_list)
                    
                    page.wait_for_timeout(2000)
                    logs = driver.healing_logs
                    browser.close()
                
                st.success("✅ Test Execution Completed Successfully via Self-Healing!")
                if logs:
                    save_healing_logs(logs)
            except Exception as e:
                st.error(f"Execution failed: {str(e)}")

    # Persistent Audit Logs from SQLite (always visible even after refresh)
    all_logs = fetch_all_healing_logs()
    if all_logs:
        st.markdown("### 📋 Persistent Self-Healing Audit Logs")
        df = pd.DataFrame(all_logs)
        st.table(df)
        st.download_button(
            label="📥 Export Audit Logs (CSV)",
            data=df.to_csv(index=False),
            file_name="self_healing_audit_logs.csv",
            mime="text/csv"
        )

# --- TAB 3: RISK PREDICTOR ---
with tab3:
    st.subheader("Predictive Test Selection & Commit Risk Analysis")
    code_diff = st.text_area(
        "Recent Code Changes / Git Diff Summary:",
        value="Modified auth_controller.py: Updated login validation regex and changed session timeout from 30m to 15m. Updated discount calculation in cart_service.py.",
        height=120
    )
    existing_suite = st.text_area("Existing Requirements / Test Coverage:", value=default_reqs, height=120)
    
    if st.button("🔍 Predict Regression Risk", key="risk_btn"):
        with st.spinner("Evaluating commit impact with Gemini..."):
            analysis = predict_risk(code_diff, existing_suite)
            st.markdown("### 📈 Risk Assessment Report")
            st.markdown(analysis)