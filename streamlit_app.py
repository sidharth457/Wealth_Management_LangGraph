import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from main import run_analysis
import tempfile
import base64
from pathlib import Path

# Load environment variables
load_dotenv()

# Set page config
st.set_page_config(
    page_title="Wealth Management Report",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {font-size: 2.5rem; color: #1E88E5; margin-bottom: 1rem;}
    .sub-header {font-size: 1.5rem; color: #42A5F5; margin: 1.5rem 0 1rem 0;}
    .success-box {background-color: #E8F5E9; padding: 1rem; border-radius: 0.5rem; margin: 1rem 0;}
    .info-box {background-color: #E3F2FD; padding: 1rem; border-radius: 0.5rem; margin: 1rem 0;}
    .stButton>button {background-color: #1E88E5; color: white;}
    .stButton>button:hover {background-color: #1565C0;}
    .report-container {margin-top: 2rem;}
    </style>
""", unsafe_allow_html=True)

def get_binary_file_downloader_html(bin_file, file_label='File'):
    """Generates a link to download the given file."""
    with open(bin_file, 'rb') as f:
        data = f.read()
    bin_str = base64.b64encode(data).decode()
    href = f'<a href="data:application/octet-stream;base64,{bin_str}" download="{os.path.basename(bin_file)}">Download {file_label}</a>'
    return href

def main():
    st.title('📊 Wealth Management Report Generator')
    
    st.markdown("""
    Welcome to the Wealth Management Report Generator. Upload your financial data in CSV format 
    to generate a comprehensive wealth management report with personalized recommendations.
    """)
    
    # File upload section
    st.markdown("### 1. Upload Your Financial Data")
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    
    if uploaded_file is not None:
        # Save uploaded file to a temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        st.success("File uploaded successfully!")
        
        # Display sample data
        if st.checkbox("Preview uploaded data"):
            df = pd.read_csv(tmp_file_path)
            st.dataframe(df.head())
        
        # Run analysis button
        if st.button("Generate Wealth Management Report"):
            with st.spinner('Analyzing your financial data and generating report... This may take a few minutes.'):
                try:
                    # Run the analysis
                    output_dir = Path("output")
                    output_dir.mkdir(exist_ok=True)
                    output_file = output_dir / "wealth_report.md"
                    
                    # Run the analysis
                    run_analysis(tmp_file_path, str(output_file))
                    
                    # Display success message
                    st.success("Analysis complete!")
                    
                    # Display the report
                    with open(output_file, 'r', encoding='utf-8') as f:
                        report_content = f.read()
                    
                    # Display report in expandable sections
                    st.markdown("### 📄 Your Wealth Management Report")
                    
                    # Add download button
                    st.markdown("""
                    <div style="margin: 10px 0 20px 0;">
                        <a href="data:text/markdown;base64,{}" download="wealth_management_report.md">
                            <button style="background-color: #1E88E5; color: white; padding: 8px 16px; border: none; border-radius: 4px; cursor: pointer;">
                                📥 Download Full Report
                            </button>
                        </a>
                    </div>
                    """.format(base64.b64encode(report_content.encode()).decode()), unsafe_allow_html=True)
                    
                    # Display the report content
                    st.markdown(report_content, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
                    st.exception(e)  # Show detailed error for debugging
            
            # Clean up temporary file
            try:
                os.unlink(tmp_file_path)
            except:
                pass
    else:
        st.info("Please upload a CSV file to get started.")

if __name__ == "__main__":
    main()
