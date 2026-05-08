
import streamlit as st
import os
import time
from collector import DataCollector
from browser_tester import BrowserTester
from lighthouse_runner import LighthouseRunner
from llm_agent import generate_bug_report
from dotenv import load_dotenv

# Load API keys
load_dotenv()

# --- Page Configuration ---
st.set_page_config(page_title="AI QA Tester", page_icon="🐞", layout="wide")

st.title("🐞 AI-Powered Website Quality Assessor")
st.markdown("Enter a website URL below to run a full **Functional, Security, Performance, and SEO** audit using LLMs.")

# --- Sidebar for Settings ---
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Groq API Key (Optional)", type="password", help="Leave empty if set in .env")
    if api_key:
        os.environ["GROQ_API_KEY"] = api_key
    
    st.info("This tool uses **Llama 4 Scout** (or similar) to analyze screenshots and logs.")

# --- Main Input ---
target_url = st.text_input("Target Website URL", "https://othoba.com")
start_btn = st.button("🚀 Start Quality Assurance Audit", type="primary")

# --- The Audit Logic ---
if start_btn:
    if not target_url.startswith("http"):
        st.error("Please enter a valid URL starting with http:// or https://")
    else:
        # Create a status container to show progress
        status_container = st.status("Initializing Test Suite...", expanded=True)
        
        try:
            # 1. Static Analysis
            status_container.write("🔍 Running Static Analysis (Links, Security, SEO)...")
            collector = DataCollector(target_url)
            static_data = collector.run_static_checks()
            status_container.write("✅ Static Analysis Complete")

            # 2. Lighthouse Analysis
            status_container.write("⚡ Running Lighthouse (Core Web Vitals)...")
            lh = LighthouseRunner(target_url)
            lighthouse_data = lh.run()
            if "error" in lighthouse_data:
                st.warning(f"Lighthouse Warning: {lighthouse_data['error']}")
            status_container.write("✅ Lighthouse Complete")

            # 3. Dynamic Visual Analysis
            status_container.write("📸 Capturing Screenshots & Visual Elements...")
            browser = BrowserTester(target_url)
            dynamic_data = browser.run_dynamic_tests()
            status_container.write("✅ Visual Analysis Complete")
            
            # Combine Logs
            full_logs = {**static_data, **lighthouse_data, **dynamic_data}
            
            # 4. LLM Analysis
            status_container.write("🧠 Sending data to AI Agent for reasoning...")
            final_report = generate_bug_report(str(full_logs), "page_screenshot.png")
            
            status_container.update(label="Audit Complete!", state="complete", expanded=False)

            # --- Display Results ---
            st.divider()
            
            # Two columns: Report on left, Screenshot on right
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("📝 Automated Bug Report")
                st.markdown(final_report)
                
                # Download Button
                st.download_button(
                    label="📥 Download Report as Markdown",
                    data=final_report,
                    file_name="bug_report.md",
                    mime="text/markdown"
                )

            with col2:
                st.subheader("👁️ Visual Context")
                if os.path.exists("page_screenshot.png"):
                    st.image("page_screenshot.png", caption="Screenshot analyzed by AI")
                else:
                    st.warning("No screenshot available.")
                
                with st.expander("View Raw JSON Logs"):
                    st.json(full_logs)

        except Exception as e:
            status_container.update(label="Error Occurred", state="error")
            st.error(f"An critical error occurred: {str(e)}")
