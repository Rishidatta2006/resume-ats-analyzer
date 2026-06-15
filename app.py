import streamlit as st
import tempfile
import os
from resume_analyzer.text_extractor import TextExtractor
from resume_analyzer.format_checker import FormatChecker
from resume_analyzer.section_detector import SectionDetector
from resume_analyzer.job_matcher import JobMatcher
from resume_analyzer.language_analyzer import LanguageAnalyzer
from resume_analyzer.report_generator import ReportGenerator

def main():
    # Page configuration
    st.set_page_config(
        page_title="Resume ATS Analyzer",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
    }
    .stTextArea>div>div>textarea {
        height: 200px;
    }
    .report-box {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        margin-top: 1rem;
    }
    .metric-box {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.title("📄 Resume ATS Analyzer")
        st.markdown("""
        ### About
        This tool analyzes your resume for ATS (Applicant Tracking System) compatibility and provides actionable feedback.
        
        ### Features
        - 📄 PDF and DOCX support
        - 🛠️ ATS formatting checks
        - 🧠 Section analysis
        - 🔍 Job description matching
        - ✍️ Language analysis
        - 📊 Comprehensive reporting
        
        ### Tips
        1. Upload your resume
        2. Add job description (optional)
        3. Get detailed analysis
        4. Save your report
        """)
        
        st.markdown("---")
        st.markdown("Made with ❤️ by Resume Analyzer Team")
    
    # Main content
    st.title("Resume Analysis Dashboard")
    
    # File upload section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Upload Your Resume")
        uploaded_file = st.file_uploader(
            "Choose a PDF or DOCX file",
            type=['pdf', 'docx'],
            help="Supported formats: PDF, DOCX"
        )
    
    with col2:
        st.subheader("Job Description")
        job_description = st.text_area(
            "Paste job description (optional)",
            height=200,
            help="Add job description for targeted analysis"
        )
    
    # Analysis controls
    if uploaded_file is not None:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            file_path = tmp_file.name
        
        try:
            # Initialize analyzers
            text_extractor = TextExtractor()
            format_checker = FormatChecker()
            section_detector = SectionDetector()
            job_matcher = JobMatcher()
            language_analyzer = LanguageAnalyzer()
            report_generator = ReportGenerator()
            
            # Extract text
            with st.spinner("Extracting text from resume..."):
                resume_text, error = text_extractor.extract_text(file_path)
                if error:
                    st.error(f"Error extracting text: {error}")
                    return
            
            # Analysis progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Check formatting
            status_text.text("Checking formatting...")
            format_issues = format_checker.check_format(file_path, resume_text)
            progress_bar.progress(20)
            
            # Check sections
            status_text.text("Analyzing sections...")
            section_issues = section_detector.detect_sections(resume_text)
            progress_bar.progress(40)
            
            # Check job match
            status_text.text("Matching with job description...")
            job_match_score = 0.0
            missing_keywords = []
            if job_description:
                job_match_score, missing_keywords = job_matcher.match_resume(resume_text, job_description)
            progress_bar.progress(60)
            
            # Check language
            status_text.text("Analyzing language...")
            language_issues = language_analyzer.analyze_language(resume_text)
            progress_bar.progress(80)
            
            # Generate report
            status_text.text("Generating report...")
            report = report_generator.generate_report(
                format_issues,
                section_issues,
                job_match_score,
                missing_keywords,
                language_issues
            )
            progress_bar.progress(100)
            status_text.text("Analysis complete!")
            
            # Display metrics
            st.markdown("### Analysis Metrics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="metric-box">
                    <h3>ATS Score</h3>
                    <h2>{:.0%}</h2>
                </div>
                """.format(job_match_score), unsafe_allow_html=True)
            
            with col2:
                total_issues = len(format_issues) + len(section_issues) + len(missing_keywords) + len(language_issues)
                st.markdown("""
                <div class="metric-box">
                    <h3>Total Issues</h3>
                    <h2>{}</h2>
                </div>
                """.format(total_issues), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="metric-box">
                    <h3>Missing Sections</h3>
                    <h2>{}</h2>
                </div>
                """.format(len(section_issues)), unsafe_allow_html=True)
            
            # Display report
            st.markdown("### Detailed Analysis")
            st.markdown('<div class="report-box">', unsafe_allow_html=True)
            st.markdown(report)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Save report options
            st.markdown("### Save Report")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Save as Markdown"):
                    report_path = "resume_analysis_report.md"
                    report_generator.save_report(report, report_path)
                    st.success(f"Report saved to {report_path}")
            
            with col2:
                if st.button("Save Analysis Data"):
                    json_path = "resume_analysis_data.json"
                    report_generator.save_issues_json(
                        format_issues,
                        section_issues,
                        job_match_score,
                        missing_keywords,
                        language_issues,
                        json_path
                    )
                    st.success(f"Analysis data saved to {json_path}")
            
            # Additional features
            st.markdown("### Additional Features")
            
            # Resume preview
            if st.checkbox("Show Resume Preview"):
                st.text_area("Resume Text Preview", resume_text, height=300)
            
            # Section content
            if st.checkbox("Show Section Content"):
                selected_section = st.selectbox(
                    "Select Section",
                    ["Contact", "Summary", "Experience", "Education", "Skills"]
                )
                section_content = section_detector.get_section_content(resume_text, selected_section.lower())
                st.text_area(f"{selected_section} Section", section_content, height=200)
        
        finally:
            # Clean up temporary file
            os.unlink(file_path)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center">
        <p>Need help? Contact support@resumeanalyzer.com</p>
        <p>Version 1.0.0 | Last updated: 2024</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()