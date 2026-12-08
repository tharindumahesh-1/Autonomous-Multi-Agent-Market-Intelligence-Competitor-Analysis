"""
CompetiScout - Streamlit UI
Interactive dashboard for market intelligence analysis
"""

import utils.session
import streamlit as st
from workflow import CompetiScoutWorkflow
from config import Config
import time
from pathlib import Path
import json


# Page configuration
st.set_page_config(
    page_title="CompetiScout - Market Intelligence",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        color: #856404;
    }
    .report-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if "workflow" not in st.session_state:
        st.session_state.workflow = None
    if "report_generated" not in st.session_state:
        st.session_state.report_generated = False
    if "final_state" not in st.session_state:
        st.session_state.final_state = None
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def main():
    """Main Streamlit application"""
    
    initialize_session_state()
    
    # Header
    
    st.markdown(
        '<div class="subtitle">Autonomous Multi-Agent Market Intelligence & Competitor Analysis</div>',
        unsafe_allow_html=True
    )
    
    # Sidebar
    with st.sidebar:
        st.header(" Configuration")
        try:
            Config.validate()
            st.success("API Keys Configured")
        except ValueError as e:
            st.error(f" {str(e)}")
            st.info("Please set up your `.env` file with required API keys.")
            st.stop()
        
        st.markdown("---")
        
        st.header("About")
        st.markdown("""
        **CompetiScout** uses a multi-agent AI system to:
        
        -  **Strategist**: Plans research approach
        -  **Field Agent**: Searches real-time web data
        -  **Librarian**: Extracts & indexes information
        -  **Consultant**: Generates SWOT analysis
        
        **Powered by:**
        - Google Gemini 1.5 Pro
        - Tavily AI Search
        - FAISS Vector Database
        - LangGraph Orchestration
        """)
        
        st.markdown("---")
        
        # Statistics
        if st.session_state.final_state:
            st.header("Session Stats")
            state = st.session_state.final_state
            
            # Only show stats if report was successfully generated
            if state.get('final_report'):
                st.metric("Execution Time", 
                         f"{state['final_report']['execution_time']:.1f}s")
                st.metric("Searches Performed", 
                         len(state.get('search_results', {})))
                st.metric("Pages Scraped", 
                         len(state.get('scraped_data', [])))
            else:
                st.warning("⚠️ Analysis incomplete - check errors below")
    
    # Main content area
    tab1, tab2, tab3 = st.tabs(["🔍 Analysis", "💬 Q&A", "📥 Export"])
    
    with tab1:
        render_analysis_tab()
    
    with tab2:
        render_qa_tab()
    
    with tab3:
        render_export_tab()


def render_analysis_tab():
    """Render the main analysis interface"""
    
    st.header("Market Intelligence Analysis")
    
    # Input form
    with st.form("analysis_form"):
        st.subheader("Enter Your Research Query")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            industry_query = st.text_input(
                "Industry or Product to Analyze",
                placeholder="e.g., CRM software for small businesses, AI writing tools, project management SaaS",
                help="Be specific about the market segment you want to analyze"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            submit_button = st.form_submit_button(
                "🚀 Start Analysis",
                type="primary",
                use_container_width=True
            )
        
        # Example queries
        with st.expander(" Example Queries"):
            st.markdown("""
            - "AI-powered video editing software for content creators"
            - "Cloud-based accounting tools for freelancers"
            - "E-learning platforms for corporate training"
            - "Task management apps for remote teams"
            - "Customer support chatbot solutions"
            """)
    
    # Process query
    if submit_button:
        if not industry_query:
            st.warning(" Please enter a research query")
            return
        
        # Initialize workflow
        st.session_state.workflow = CompetiScoutWorkflow()
        st.session_state.session_id = f"session_{int(time.time())}"
        
        # Progress tracking
        progress_container = st.container()
        
        with progress_container:
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Status updates
            stages = [
                ("🧠 Strategist: Creating research plan...", 20),
                ("🔍 Field Agent: Searching web sources...", 40),
                ("📖 Librarian: Extracting data...", 60),
                ("📊 Building knowledge base...", 80),
                ("💬 Consultant: Generating report...", 90),
            ]
            
            # Run workflow in background (simulated progress)
            for stage, progress in stages:
                status_text.text(stage)
                progress_bar.progress(progress)
                time.sleep(0.5)
            
            # Execute actual workflow
            try:
                final_state = st.session_state.workflow.run(
                    industry_query=industry_query,
                    session_id=st.session_state.session_id
                )
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis complete!")
                
                # Store results
                st.session_state.final_state = final_state
                st.session_state.report_generated = True
                
                time.sleep(1)
                st.rerun()
                
            except Exception as e:
                st.error(f"Analysis failed: {str(e)}")
                st.exception(e)
    
    # Display report
    if st.session_state.report_generated and st.session_state.final_state:
        display_report(st.session_state.final_state)


def display_report(final_state):
    """Display the generated report"""
    
    report = final_state.get("final_report")
    
    if not report:
        st.error("❌ Report generation failed")
        
        # Show errors if available
        if final_state.get("errors"):
            st.warning(f"⚠️ {len(final_state['errors'])} error(s) encountered:")
            with st.expander("View Error Details"):
                for i, error in enumerate(final_state["errors"], 1):
                    st.text(f"{i}. {error}")
        
        # Show helpful message about API quota
        if any("429" in str(e) or "quota" in str(e).lower() for e in final_state.get("errors", [])):
            st.info("""
            💡 **API Quota Exceeded**
            
            Your Google Gemini API free tier has reached its daily limit (20 requests/day).
            
            **Solutions:**
            1. Wait 24 hours for quota reset
            2. Upgrade to paid tier at https://ai.google.dev/pricing
            3. Use a different API key
            """)
        
        return
    
    st.markdown("---")
    
    # Success message
    st.markdown(
        '<div class="success-box">✅ <strong>Analysis Complete!</strong> '
        f'Report generated in {report["execution_time"]:.1f} seconds</div>',
        unsafe_allow_html=True
    )
    
    # Report content
    st.markdown('<div class="report-section">', unsafe_allow_html=True)
    st.markdown(report["content"])
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Metadata
    with st.expander("📊 Report Metadata"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Word Count", report["word_count"])
        
        with col2:
            st.metric("Sections", len(report.get("sections", {})))
        
        with col3:
            st.metric("Sources", len(final_state.get("scraped_data", [])))
        
        # Errors
        if final_state.get("errors"):
            st.warning(f"⚠️ {len(final_state['errors'])} warnings encountered")
            for error in final_state["errors"]:
                st.text(f"- {error}")


def render_qa_tab():
    """Render the Q&A interface for follow-up questions"""
    
    st.header("💬 Ask Follow-Up Questions")
    
    if not st.session_state.report_generated:
        st.info("📄 Generate a report first to ask follow-up questions")
        return
    
    st.markdown("""
    Ask specific questions about the analysis. The AI will answer based on the 
    research data gathered during the analysis.
    """)
    
    # Display chat history
    for i, (question, answer) in enumerate(st.session_state.chat_history):
        with st.container():
            st.markdown(f"**Q{i+1}:** {question}")
            st.markdown(f"**A:** {answer}")
            st.markdown("---")
    
    # Question input
    with st.form("qa_form", clear_on_submit=True):
        question = st.text_input(
            "Your Question",
            placeholder="e.g., Which competitor has the most affordable pricing?"
        )
        
        ask_button = st.form_submit_button("Ask", type="primary")
    
    if ask_button and question:
        with st.spinner(" Thinking..."):
            try:
                answer = st.session_state.workflow.answer_followup_question(
                    question=question,
                    session_id=st.session_state.session_id,
                    previous_report=st.session_state.final_state["final_report"]["content"]
                )
                
                # Add to history
                st.session_state.chat_history.append((question, answer))
                st.rerun()
                
            except Exception as e:
                st.error(f" Failed to answer: {str(e)}")


def render_export_tab():
    """Render export options"""
    
    st.header(" Export Report")
    
    if not st.session_state.report_generated:
        st.info(" Generate a report first to export")
        return
    
    report = st.session_state.final_state["final_report"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(" Markdown")
        st.download_button(
            label="Download as Markdown",
            data=report["content"],
            file_name=f"competiscout_report_{st.session_state.session_id}.md",
            mime="text/markdown",
            use_container_width=True
        )
    
    with col2:
        st.subheader(" JSON")
        
        # Export full state as JSON
        export_data = {
            "query": st.session_state.final_state["industry_query"],
            "report": report["content"],
            "metadata": {
                "session_id": st.session_state.session_id,
                "execution_time": report["execution_time"],
                "word_count": report["word_count"],
                "sources": [d["url"] for d in st.session_state.final_state.get("scraped_data", [])]
            }
        }
        
        st.download_button(
            label="Download as JSON",
            data=json.dumps(export_data, indent=2),
            file_name=f"competiscout_data_{st.session_state.session_id}.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Raw data
    with st.expander(" View Raw Data"):
        st.json(st.session_state.final_state)


if __name__ == "__main__":
    main()
