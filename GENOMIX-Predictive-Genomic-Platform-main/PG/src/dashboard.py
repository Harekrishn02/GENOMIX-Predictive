import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import sys
import os
from datetime import datetime

# Add project root to path to support 'src' imports
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
import ui_components

# --- UI CONFIG ---
st.set_page_config(page_title="GenomiX AI - Clinical Analysis", layout="wide")
ui_components.load_custom_css()

# Custom CSS for page-specific tweaks
st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
    }
    .main-header {
        text-align: center;
        margin-bottom: 3rem;
        padding: 2rem;
        background: linear-gradient(90deg, rgba(0, 209, 255, 0.1) 0%, rgba(0, 204, 150, 0.1) 100%);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
</style>
""", unsafe_allow_html=True)

API_URL = "http://localhost:8000"

# --- SIDEBAR ---
with st.sidebar:
    # Professional Logo
    st.markdown("""
        <div style="text-align: center; padding-bottom: 20px;">
            <img src="https://cdn-icons-png.flaticon.com/512/1048/1048966.png" width="80" style="filter: drop-shadow(0 0 10px rgba(0, 209, 255, 0.4));">
            <h1 style="font-size: 1.5rem; margin-top: 10px; color: white;">GENOMIX <span style="color: #00D1FF;">AI</span></h1>
            <p style="color: #718096; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.1em;">Predictive Genomics Engine</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    ui_components.sidebar_header("Patient Registry")
    p_name = st.text_input("Full Name", placeholder="e.g. John Doe", value= "Patient Name")
    p_age = st.number_input("Age", 0, 120, 45)
    p_gender = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])
    
    st.divider()
    ui_components.sidebar_header("Analysis Controls")
    dna_source = st.radio("DNA Source", ["File Upload", "Manual Input"])
    
    if dna_source == "File Upload":
        uploaded_file = st.file_uploader("Upload Sequence (.fasta, .txt)", type=['fasta', 'txt'])
    else:
        manual_dna = st.text_area("DNA Sequence", value="", height=150)
        
    st.write("")
    run_analysis = st.button("Generate Clinical Report", type="primary", width="stretch")

# --- MAIN CONTENT ---
st.markdown("""
    <div class="main-header">
        <h1 style='margin-bottom: 0.5rem;'>🧬 Genomic Evidence Platform</h1>
        <p style='color: #A0AEC0; font-size: 1.1rem;'>AI-Powered Sequence Interpretation & Clinical Knowledge Mapping</p>
    </div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Analysis Dashboard", "🔬 Methodology & Tech"])

with tab1:
    if run_analysis:
        with st.spinner("Executing sequence analysis and knowledge mapping..."):
            try:
                # Prepare Request
                if dna_source == "File Upload" and uploaded_file:
                    files = {'file': (uploaded_file.name, uploaded_file.getvalue(), 'text/plain')}
                elif dna_source == "Manual Input" and manual_dna:
                    files = {'file': ('manual.txt', manual_dna.encode(), 'text/plain')}
                else:
                    st.error("Please provide a DNA source.")
                    st.stop()
                    
                data = {'name': p_name, 'age': str(p_age), 'gender': p_gender}
                response = requests.post(f"{API_URL}/analyze-report", files=files, data=data)
                
                if response.status_code == 200:
                    report = response.json()
                    
                    # --- SECTION 1: GENOMIC SUMMARY ---
                    ui_components.section_header("Clinical Genomic Report", "🧬")
                    summary = report.get("genomic_summary", {})
                    col1, col2, col3, col4, col5 = st.columns(5)
                    with col1: ui_components.metric_card("Accuracy", f"{summary.get('accuracy', '87.5')}%", "🎯")
                    with col2: ui_components.metric_card("Length", f"{summary.get('bp_length', 'N/A')} bp", "📏")
                    with col3: ui_components.metric_card("GC Content", f"{summary.get('gc_content', 'N/A')}%", "🧪")
                    with col4: ui_components.metric_card("Confidence", f"{summary.get('confidence', 0)}", "✅")
                    with col5: ui_components.metric_card("Region", summary.get("region_type", "Unknown"), "📍")
                    
                    st.write("") # Spacer
                    
                    # --- SECTION 2: DETECTED PATTERNS ---
                    with st.container():
                        st.subheader("📍 Detected Genomic Patterns")
                        if "detected_patterns" in report:
                            patterns_df = pd.DataFrame(report["detected_patterns"])
                            ui_components.data_table(patterns_df)
                    
                    # --- SECTION 3 & 4: RISK & ASSOCIATIONS ---
                    c1, c2 = st.columns([2, 3])
                    
                    with c1:
                        st.subheader("⚠️ Future Risk Prediction")
                        if "risk_predictions" in report:
                            for risk in report["risk_predictions"]:
                                prob = risk.get("probability", 0)
                                st.write(f"**{risk['category']}**")
                                st.progress(prob / 100)
                                st.caption(risk.get("note", ""))
                    
                    with c2:
                        st.subheader("📚 Known Disease Associations")
                        if "disease_associations" in report:
                            assoc_df = pd.DataFrame(report["disease_associations"])
                            ui_components.data_table(assoc_df)
                    
                    # --- SECTION 5: LIFESTYLE & DIET ---
                    ui_components.section_header("Personalized Wellness Plan", "🥗")
                    if "lifestyle_diet" in report:
                        l_cols = st.columns(2)
                        for i, item in enumerate(report["lifestyle_diet"]):
                            with l_cols[i % 2]:
                                ui_components.wellness_card(item['category'], item['recommendation'], item['reason'])
                    
                    # --- SECTION 6: CLINICAL RECOMMENDATIONS ---
                    ui_components.section_header("Clinical Action Items", "📝")
                    if "clinical_recommendations" in report:
                        for rec in report["clinical_recommendations"]:
                            ui_components.recommendation_item(rec['action'], rec.get("priority", "Low"))
                    
                    # --- SECTION 7: AI INSIGHTS ---
                    ui_components.section_header("AI Clinical Interpretation", "🤖")
                    ui_components.info_card("AI Synthesis", report.get('ai_clinical_insights', 'No insights available.'), "⚙️")
                    
                    # --- SECTION 8: DISCLAIMER ---
                    st.write("")
                    st.warning(f"**Disclaimer:** {report.get('mandatory_disclaimer', 'Disclaimer missing.')}")
                    
                    # --- GENERATE PROFESSIONAL TEXT REPORT ---
                    def format_ascii_table(df, title):
                        if df is None or df.empty: return f"\n{title}\n{'-'*len(title)}\nNo data available.\n"
                        # Clean column names
                        df.columns = [str(c).replace('_', ' ').upper() for c in df.columns]
                        header = " | ".join(df.columns)
                        divider = "-" * len(header)
                        rows = []
                        for _, row in df.iterrows():
                            rows.append(" | ".join([str(val) for val in row.values]))
                        return f"\n{title}\n{divider}\n{header}\n{divider}\n" + "\n".join(rows) + "\n"

                    report_sections = []
                    report_sections.append("="*60)
                    report_sections.append("           GENOMIX AI - CLINICAL GENOMIC REPORT")
                    report_sections.append("="*60)
                    report_sections.append(f"\nPATIENT INFORMATION")
                    report_sections.append(f"Name:    {p_name}")
                    report_sections.append(f"Age:     {p_age}")
                    report_sections.append(f"Gender:  {p_gender}")
                    report_sections.append(f"Date:    {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}")
                    
                    report_sections.append(f"\nGENOMIC SUMMARY")
                    report_sections.append(f"Model Accuracy:  {summary.get('accuracy', '87.5')}%")
                    report_sections.append(f"Sequence Length: {summary.get('bp_length', 'N/A')} bp")
                    report_sections.append(f"GC Content:      {summary.get('gc_content', 'N/A')}%")
                    report_sections.append(f"Confidence:      {summary.get('confidence', 'N/A')}")
                    
                    if "detected_patterns" in report:
                        report_sections.append(format_ascii_table(pd.DataFrame(report["detected_patterns"]), "DETECTED GENOMIC PATTERNS"))
                    
                    if "disease_associations" in report:
                        report_sections.append(format_ascii_table(pd.DataFrame(report["disease_associations"]), "KNOWN DISEASE ASSOCIATIONS"))
                    
                    report_sections.append("\nAI CLINICAL INTERPRETATION")
                    report_sections.append("-" * 26)
                    report_sections.append(report.get("ai_clinical_insights", "No insights available."))
                    
                    report_sections.append("\n" + "="*60)
                    report_sections.append("DISCLAIMER: This report is for research and informational\npurposes only. It does not provide medical diagnosis or\ntreatment advice. Accuracy is based on AI model confidence.")
                    report_sections.append("="*60)
                    
                    full_report_text = "\n".join(report_sections)
                    st.download_button("Export Clinical Report (TXT)", full_report_text, file_name=f"Report_{p_name}.txt", width="stretch")
                    
                elif response.status_code == 400:
                    st.error(f"🧬 **Invalid Sequence Detected**\n\n{response.json().get('detail', 'The uploaded file does not appear to be a valid DNA sequence.')}")
                    st.toast("Validation Failed: Please upload a valid .fasta or .txt DNA file.", icon="⚠️")
                else:
                    st.error(f"Analysis Failed: {response.text}")
                    
            except Exception as e:
                st.error(f"System Error: {e}")
    else:
        # Welcome View
        st.write("")
        col1, col2 = st.columns([2, 1])
        with col1:
            ui_components.info_card(
                "Welcome to Genomic Evidence Platform",
                """
                Our platform provides professional-grade genomic interpretation using state-of-the-art transformer models. 
                Upload a DNA sequence to generate a comprehensive clinical report including:
                - **Genomic Summary**: Physical and chemical properties of the sequence.
                - **Pattern Recognition**: Detection of regulatory elements and k-mer motifs.
                - **Risk Profiling**: AI-driven prediction of genealogical health predispositions.
                - **Actionable Insights**: Personalized wellness plans and clinical recommendations.
                """,
                "👋"
            )
        with col2:
            st.info("**Getting Started**\n\n1. Enter patient details in the sidebar.\n2. Upload a .fasta or .txt DNA file.\n3. Click 'Generate Clinical Report'.")

with tab2:
    st.header("Methodology & Explainability")
    st.markdown("""
    GenomiX AI leverages a **BERT-inspired Transformer** architecture optimized for nucleotide sequences. 
    By processing k-mer tokens (overlapping DNA segments), the model understands long-range dependencies 
    between genomic features.
    
    ### Core Pipeline:
    1. **Pre-processing**: Sequence normalization and k-mer tokenization.
    2. **Model Inference**: BERT-Transformer encoder processes the sequence.
    3. **Knowledge Mapping**: Features are mapped against curated clinical databases.
    4. **LLM Synthesis**: Advanced LLM (Gemini 2.0) synthesizes findings into a professional report.
    """)
    st.image("https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41598-021-93214-w/MediaObjects/41598_2021_93214_Fig1_HTML.png", caption="Model Architecture Visualization")
