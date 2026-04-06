import streamlit as st

def load_custom_css():
    """Loads custom CSS for premium UI styling."""
    css = """
    <style>
        /* Glassmorphism Card Style */
        .glass-card {
            background: rgba(26, 28, 35, 0.7);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            transition: transform 0.2s ease-in-out;
        }
        .glass-card:hover {
            transform: translateY(-2px);
            border: 1px solid rgba(0, 209, 255, 0.3);
        }
        
        /* Metric Card Style */
        .metric-card {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 1rem;
            background: rgba(30, 32, 40, 0.5);
            border-radius: 8px;
            border-left: 4px solid #00D1FF;
        }
        .metric-label {
            font-size: 0.85rem;
            color: #A0AEC0;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.25rem;
        }
        .metric-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        
        /* Recommendation Item */
        .rec-item {
            display: flex;
            align-items: center;
            padding: 0.75rem;
            background: rgba(255, 255, 255, 0.03);
            border-radius: 8px;
            margin-bottom: 0.5rem;
            border-left: 4px solid #CBD5E0;
        }
        .rec-priority-high { border-left-color: #FF4B4B; }
        .rec-priority-medium { border-left-color: #FFA800; }
        .rec-priority-low { border-left-color: #00CC96; }
        
        .rec-content {
            margin-left: 1rem;
            flex-grow: 1;
        }
        .rec-action {
            font-weight: 600;
            color: #E2E8F0;
        }
        .rec-priority-tag {
            font-size: 0.7rem;
            padding: 0.1rem 0.4rem;
            border-radius: 4px;
            text-transform: uppercase;
            background: rgba(255, 255, 255, 0.1);
            color: #A0AEC0;
        }
        
        /* Wellness Card */
        .wellness-card {
            background: rgba(26, 28, 35, 0.8);
            border-radius: 10px;
            padding: 1.25rem;
            border-top: 3px solid #00D1FF;
            height: 100%;
        }
        .wellness-cat {
            color: #00D1FF;
            font-weight: 700;
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
        }
        .wellness-rec {
            color: #F7FAFC;
            font-size: 1rem;
            margin-bottom: 0.75rem;
        }
        .wellness-reason {
            color: #A0AEC0;
            font-style: italic;
            font-size: 0.85rem;
        }
        
        /* Section Header */
        .section-header {
            display: flex;
            align-items: center;
            margin-top: 2rem;
            margin-bottom: 1rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            padding-bottom: 0.5rem;
        }
        .section-icon {
            font-size: 1.5rem;
            margin-right: 0.75rem;
        }
        .section-title {
            font-size: 1.25rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        
        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #11141D !important;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }
        [data-testid="stSidebar"] .stMarkdown h1, 
        [data-testid="stSidebar"] .stMarkdown h2, 
        [data-testid="stSidebar"] .stMarkdown h3 {
            color: #FFFFFF !important;
            font-family: 'Inter', sans-serif;
            letter-spacing: -0.02em;
        }
        
        /* Sidebar Input Containers */
        [data-testid="stSidebar"] .stTextInput, 
        [data-testid="stSidebar"] .stNumberInput, 
        [data-testid="stSidebar"] .stSelectbox {
            background: rgba(255, 255, 255, 0.02);
            border-radius: 8px;
            padding: 4px;
            margin-bottom: 0.5rem;
        }
        
        /* Custom Sidebar Header */
        .sidebar-header {
            font-size: 0.75rem;
            font-weight: 700;
            color: #4A5568;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            margin-top: 1.5rem;
            margin-bottom: 0.75rem;
            border-left: 3px solid #00D1FF;
            padding-left: 0.75rem;
        }

    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def sidebar_header(title):
    """Displays a styled header for the sidebar sections."""
    st.markdown(f'<div class="sidebar-header">{title}</div>', unsafe_allow_html=True)

def data_table(df):
    """Renders a professional HTML table with text wrapping."""
    html = """
    <style>
        .custom-table {
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
            font-size: 0.9rem;
            background-color: rgba(26, 28, 35, 0.4);
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }
        .custom-table th {
            background-color: rgba(0, 209, 255, 0.1);
            color: #00D1FF;
            font-weight: 700;
            text-align: left;
            padding: 12px 15px;
            text-transform: uppercase;
            font-size: 0.8rem;
            letter-spacing: 0.05em;
            border-bottom: 2px solid rgba(0, 209, 255, 0.2);
        }
        .custom-table td {
            padding: 12px 15px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            color: #E2E8F0;
            line-height: 1.4;
            vertical-align: top;
        }
        .custom-table tr:last-child td {
            border-bottom: none;
        }
        .custom-table tr:hover {
            background-color: rgba(255, 255, 255, 0.02);
        }
        .risk-tag {
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
        }
        .risk-high { background: rgba(255, 75, 75, 0.2); color: #FF4B4B; }
        .risk-moderate { background: rgba(255, 168, 0, 0.2); color: #FFA800; }
        .risk-low { background: rgba(0, 204, 150, 0.2); color: #00CC96; }
    </style>
    """
    
    table_html = '<table class="custom-table"><thead><tr>'
    for col in df.columns:
        table_html += f'<th>{col.replace("_", " ")}</th>'
    table_html += '</tr></thead><tbody>'
    
    for _, row in df.iterrows():
        table_html += '<tr>'
        for col in df.columns:
            val = row[col]
            # Special handling for risk levels
            if col == 'risk_level':
                risk_cls = f"risk-{str(val).lower()}"
                table_html += f'<td><span class="risk-tag {risk_cls}">{val}</span></td>'
            else:
                table_html += f'<td>{val}</td>'
        table_html += '</tr>'
    table_html += '</tbody></table>'
    
    st.markdown(html + table_html, unsafe_allow_html=True)

def metric_card(label, value, icon=""):
    """Displays a custom styled metric card."""
    html = f"""
    <div class="metric-card">
        <div class="metric-label">{icon} {label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def section_header(title, icon=""):
    """Displays a styled section header."""
    html = f"""
    <div class="section-header">
        <span class="section-icon">{icon}</span>
        <span class="section-title">{title}</span>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def recommendation_item(action, priority):
    """Displays a priority-coded recommendation item."""
    p_class = f"rec-priority-{priority.lower()}"
    html = f"""
    <div class="rec-item {p_class}">
        <div class="rec-content">
            <div class="rec-action">{action}</div>
            <div class="rec-priority-tag">{priority} Priority</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def wellness_card(category, recommendation, reason):
    """Displays a stylized wellness card."""
    html = f"""
    <div class="wellness-card">
        <div class="wellness-cat">{category}</div>
        <div class="wellness-rec">{recommendation}</div>
        <div class="wellness-reason">{reason}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def info_card(title, content, icon="💡"):
    """Displays a generic glassmorphism card with title and content."""
    html = f"""
    <div class="glass-card">
        <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
            <span style="font-size: 1.25rem; margin-right: 0.5rem;">{icon}</span>
            <span style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">{title}</span>
        </div>
        <div style="color: #CBD5E0; line-height: 1.5;">
            {content}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
