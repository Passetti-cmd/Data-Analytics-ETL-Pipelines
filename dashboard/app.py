"""
Intelligence Log Extractor - Streamlit Dashboard
Professional data visualization and analytics dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import time

# Page configuration
st.set_page_config(
    page_title="Intelligence Log Extractor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL - Use environment variable or default
# In Docker: uses service name "api" (set via env var)
# Locally: uses localhost
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=60)
def fetch_health() -> Dict:
    """Fetch API health status."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.json() if response.status_code == 200 else {"status": "unhealthy"}
    except:
        return {"status": "unreachable"}


def extract_text_sync(text: str) -> Optional[Dict]:
    """Extract data synchronously."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/extract",
            data={"text": text},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None


def upload_file_async(file) -> Optional[str]:
    """Upload file for asynchronous processing."""
    try:
        files = {"file": (file.name, file.getvalue(), "text/plain")}
        response = requests.post(
            f"{API_BASE_URL}/upload",
            files=files,
            timeout=30
        )
        if response.status_code == 202:
            return response.json().get("job_id")
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None


def get_job_status(job_id: str) -> Optional[Dict]:
    """Get job status."""
    try:
        response = requests.get(f"{API_BASE_URL}/job/{job_id}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def create_visualizations(result: Dict) -> None:
    """Create visualizations from extraction results."""
    if not result:
        return
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📅 Dates Found", result.get("total_matches", {}).get("dates", 0))
    with col2:
        st.metric("💰 Monetary Values", result.get("total_matches", {}).get("monetary_values", 0))
    with col3:
        st.metric("👤 Names Found", result.get("total_matches", {}).get("names", 0))
    with col4:
        total = sum(result.get("total_matches", {}).values())
        st.metric("📊 Total Extractions", total)
    
    st.divider()
    
    # Create tabs for different visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["📅 Dates", "💰 Monetary Values", "👤 Names", "📈 Analytics"])
    
    with tab1:
        dates = result.get("dates", [])
        if dates:
            df_dates = pd.DataFrame({"Date": dates})
            st.dataframe(df_dates, use_container_width=True)
            
            # Date distribution chart
            date_counts = df_dates["Date"].value_counts().head(10)
            fig = px.bar(
                x=date_counts.index,
                y=date_counts.values,
                title="Top 10 Dates by Frequency",
                labels={"x": "Date", "y": "Frequency"}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No dates found in the text.")
    
    with tab2:
        monetary = result.get("monetary_values", [])
        if monetary:
            df_monetary = pd.DataFrame(monetary)
            st.dataframe(df_monetary, use_container_width=True)
            
            # Currency distribution
            if "currency" in df_monetary.columns:
                currency_counts = df_monetary["currency"].value_counts()
                fig = px.pie(
                    values=currency_counts.values,
                    names=currency_counts.index,
                    title="Currency Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Monetary values chart
            if "value" in df_monetary.columns:
                # Try to create a simple count chart instead
                currency_counts = df_monetary["currency"].value_counts()
                fig = px.bar(
                    x=currency_counts.index,
                    y=currency_counts.values,
                    color=currency_counts.index,
                    title="Monetary Values Count by Currency",
                    labels={"x": "Currency", "y": "Count"}
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No monetary values found in the text.")
    
    with tab3:
        names = result.get("names", [])
        if names:
            df_names = pd.DataFrame({"Name": names})
            st.dataframe(df_names, use_container_width=True)
            
            # Name frequency
            name_counts = df_names["Name"].value_counts().head(10)
            fig = px.bar(
                x=name_counts.index,
                y=name_counts.values,
                title="Top 10 Names by Frequency",
                labels={"x": "Name", "y": "Frequency"}
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No names found in the text.")
    
    with tab4:
        # Overall statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Extraction Summary")
            summary_data = {
                "Category": ["Dates", "Monetary Values", "Names"],
                "Count": [
                    result.get("total_matches", {}).get("dates", 0),
                    result.get("total_matches", {}).get("monetary_values", 0),
                    result.get("total_matches", {}).get("names", 0)
                ]
            }
            df_summary = pd.DataFrame(summary_data)
            fig = px.bar(
                df_summary,
                x="Category",
                y="Count",
                color="Category",
                title="Extraction Summary"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("⏱️ Extraction Info")
            st.write(f"**Timestamp:** {result.get('extraction_timestamp', 'N/A')}")
            st.write(f"**Total Items:** {sum(result.get('total_matches', {}).values())}")
            
            # Export options
            st.subheader("💾 Export Data")
            json_str = json.dumps(result, indent=2, ensure_ascii=False)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name=f"extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )


def main() -> None:
    """Main dashboard application."""
    # Header
    st.markdown('<h1 class="main-header">📊 Intelligence Log Extractor</h1>', unsafe_allow_html=True)
    st.markdown("### Professional Data Extraction & Analytics Dashboard")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Health Check
        health = fetch_health()
        if health.get("status") == "healthy":
            st.success("✅ API Connected")
        else:
            st.error("❌ API Unreachable")
            st.info("Make sure the API is running on http://localhost:8000")
        
        st.divider()
        
        st.header("📋 Navigation")
        page = st.radio(
            "Choose a page:",
            ["🏠 Home", "📝 Text Extraction", "📤 File Upload", "📊 History"]
        )
    
    # Main content based on page selection
    if page == "🏠 Home":
        st.header("Welcome to Intelligence Log Extractor")
        st.markdown("""
        This dashboard allows you to:
        - **Extract structured data** from text files
        - **Visualize extracted information** with interactive charts
        - **Track extraction history** and statistics
        - **Export data** in multiple formats
        
        ### Features:
        - 📅 **Date Extraction**: Multiple date formats (dd/mm/yyyy, yyyy-mm-dd, etc.)
        - 💰 **Monetary Values**: Supports R$, $, €, £ currencies
        - 👤 **Name Detection**: Identifies potential names in text
        - 📊 **Analytics**: Interactive visualizations and statistics
        - 💾 **Export**: Download results as JSON or CSV
        """)
        
        # Quick stats
        st.subheader("🚀 Quick Start")
        col1, col2 = st.columns(2)
        with col1:
            st.info("""
            **Text Extraction:**
            1. Go to "Text Extraction"
            2. Paste your text
            3. Click "Extract Data"
            4. View results and charts
            """)
        with col2:
            st.info("""
            **File Upload:**
            1. Go to "File Upload"
            2. Upload a text file
            3. Wait for processing
            4. View results
            """)
    
    elif page == "📝 Text Extraction":
        st.header("📝 Extract Data from Text")
        
        text_input = st.text_area(
            "Enter text to extract data from:",
            height=200,
            placeholder="Example:\nDate: 15/01/2024\nCustomer: John Smith\nAmount: R$ 1.500,00"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            extract_button = st.button("🔍 Extract Data", type="primary")
        
        if extract_button and text_input:
            with st.spinner("Extracting data..."):
                result = extract_text_sync(text_input)
                
                if result:
                    st.success("✅ Extraction completed!")
                    create_visualizations(result)
                else:
                    st.error("❌ Extraction failed. Please check the API connection.")
    
    elif page == "📤 File Upload":
        st.header("📤 Upload File for Extraction")
        
        uploaded_file = st.file_uploader(
            "Choose a text file",
            type=["txt", "log", "csv"],
            help="Upload a text file to extract data from"
        )
        
        if uploaded_file:
            st.info(f"📄 File: {uploaded_file.name} ({uploaded_file.size} bytes)")
            
            if st.button("🚀 Upload and Extract", type="primary"):
                with st.spinner("Uploading file..."):
                    job_id = upload_file_async(uploaded_file)
                    
                    if job_id:
                        st.success(f"✅ File uploaded! Job ID: `{job_id}`")
                        
                        # Poll for results
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for i in range(30):  # Wait up to 30 seconds
                            time.sleep(1)
                            job_status = get_job_status(job_id)
                            
                            if job_status:
                                status = job_status.get("status", "unknown")
                                status_text.text(f"Status: {status}")
                                progress_bar.progress((i + 1) / 30)
                                
                                if status == "completed":
                                    st.success("✅ Extraction completed!")
                                    result = job_status.get("result")
                                    if result:
                                        create_visualizations(result)
                                    break
                                elif status == "failed":
                                    st.error(f"❌ Extraction failed: {job_status.get('error', 'Unknown error')}")
                                    break
                        else:
                            st.warning("⏰ Processing is taking longer than expected. Please check the job status manually.")
                    else:
                        st.error("❌ Upload failed. Please check the API connection.")
    
    elif page == "📊 History":
        st.header("📊 Extraction History")
        st.info("History feature coming soon! This will show all past extractions with search and filter capabilities.")


if __name__ == "__main__":
    main()

