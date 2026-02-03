"""
Contract Analysis and Risk Assessment Bot
Main Streamlit Application
"""
import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path
import uuid
import base64

# Import our modules
from config import (
    CONTRACT_TYPES, RISK_THRESHOLDS, ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB,
    DATA_DIR, TEMPLATES_DIR, LOGS_DIR, EXPORTS_DIR
)
from src.document_parser import DocumentParser, create_parser
from src.nlp_utils import NLPProcessor, create_nlp_processor
from src.clause_extractor import ClauseExtractor, ContractClassifier, create_clause_extractor, create_contract_classifier
from src.risk_assessor import RiskAssessor, create_risk_assessor
from src.llm_analyzer import ContractAnalyzer, create_analyzer
from src.template_generator import TemplateGenerator, create_template_generator
from src.pdf_exporter import PDFExporter, create_pdf_exporter
from src.audit_logger import AuditLogger, create_audit_logger, ActionType

# Configure page
st.set_page_config(
    page_title="Contract Analysis Bot",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1a365d 0%, #2d5a87 100%);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        color: white;
    }
    .risk-critical {
        background-color: #fed7d7;
        border-left: 5px solid #e53e3e;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .risk-high {
        background-color: #feebc8;
        border-left: 5px solid #dd6b20;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .risk-medium {
        background-color: #fefcbf;
        border-left: 5px solid #d69e2e;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .risk-low {
        background-color: #c6f6d5;
        border-left: 5px solid #38a169;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    .clause-card {
        background: #f7fafc;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
        border: 1px solid #e2e8f0;
    }
    .stAlert {
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)


class ContractAnalysisApp:
    """Main Streamlit application class"""
    
    def __init__(self):
        self.parser = create_parser()
        self.nlp = create_nlp_processor()
        self.clause_extractor = create_clause_extractor()
        self.contract_classifier = create_contract_classifier()
        self.risk_assessor = create_risk_assessor()
        self.analyzer = create_analyzer()
        self.template_generator = create_template_generator()
        self.pdf_exporter = create_pdf_exporter()
        self.audit_logger = create_audit_logger()
        
        # Session state
        if 'contract_id' not in st.session_state:
            st.session_state.contract_id = None
        if 'analysis_results' not in st.session_state:
            st.session_state.analysis_results = None
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())[:16]
    
    def run(self):
        """Main application loop"""
        self.render_header()
        
        # Sidebar navigation
        page = st.sidebar.selectbox(
            "Navigation",
            ["📄 Analyze Contract", "📊 Risk Report", "📋 Clause Analysis", 
             "📝 Templates", "📥 Export", "📚 Knowledge Base", "⚙️ Settings"]
        )
        
        if page == "📄 Analyze Contract":
            self.page_analyze()
        elif page == "📊 Risk Report":
            self.page_risk_report()
        elif page == "📋 Clause Analysis":
            self.page_clause_analysis()
        elif page == "📝 Templates":
            self.page_templates()
        elif page == "📥 Export":
            self.page_export()
        elif page == "📚 Knowledge Base":
            self.page_knowledge_base()
        elif page == "⚙️ Settings":
            self.page_settings()
    
    def render_header(self):
        """Render the application header"""
        st.markdown("""
        <div class="main-header">
            <h1>⚖️ Contract Analysis & Risk Assessment Bot</h1>
            <p>AI-powered legal assistant for Indian SMEs</p>
        </div>
        """, unsafe_allow_html=True)
    
    def page_analyze(self):
        """Contract upload and analysis page"""
        st.header("📄 Upload & Analyze Contract")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload your contract (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "doc", "txt"],
            help="Maximum file size: 10 MB"
        )
        
        if uploaded_file is not None:
            # Check file size
            file_size = uploaded_file.size / (1024 * 1024)
            if file_size > MAX_FILE_SIZE_MB:
                st.error(f"File too large! Maximum size is {MAX_FILE_SIZE_MB} MB")
                return
            
            # Process the file
            with st.spinner("Processing contract..."):
                self._process_contract(uploaded_file)
        
        # Show results if available
        if st.session_state.analysis_results:
            self._render_analysis_results()
    
    def _process_contract(self, uploaded_file):
        """Process the uploaded contract"""
        try:
            # Parse document
            contract_id = str(uuid.uuid4())[:8]
            st.session_state.contract_id = contract_id
            
            # Log upload
            self.audit_logger.log_contract_upload(
                contract_id=contract_id,
                filename=uploaded_file.name,
                file_type=uploaded_file.name.split('.')[-1],
                file_size=uploaded_file.size,
                session_id=st.session_state.session_id
            )
            
            # Read file content
            file_content = uploaded_file.read()
            uploaded_file.seek(0)
            
            # Parse document
            start_time = datetime.now()
            parsed_doc = self.parser.parse(
                file_content=file_content,
                filename=uploaded_file.name
            )
            
            parse_time = (datetime.now() - start_time).total_seconds() * 1000
            
            if not parsed_doc.parse_success:
                st.error(f"Error parsing document: {parsed_doc.error_message}")
                self.audit_logger.log_contract_parse(
                    contract_id=contract_id,
                    success=False,
                    error_message=parsed_doc.error_message,
                    processing_time_ms=int(parse_time)
                )
                return
            
            # Log parse success
            self.audit_logger.log_contract_parse(
                contract_id=contract_id,
                success=True,
                word_count=parsed_doc.word_count,
                processing_time_ms=int(parse_time)
            )
            
            # Preprocess text
            text = self.nlp.preprocess_text(parsed_doc.text)
            
            # Detect language
            lang, confidence = self.nlp.detect_language(text)
            
            # Classify contract type
            contract_type, type_confidence = self.contract_classifier.classify(text)
            
            # Extract clauses
            clauses = self.clause_extractor.extract_clauses(text)
            
            # Perform risk assessment
            risk_assessment = self.risk_assessor.assess(clauses, text, contract_id)
            
            # Generate LLM summary
            summary = self.analyzer.generate_summary(text, contract_type)
            
            # Store results
            st.session_state.analysis_results = {
                "contract_id": contract_id,
                "filename": uploaded_file.name,
                "file_type": parsed_doc.file_type,
                "text": text,
                "contract_type": contract_type,
                "language": lang,
                "word_count": parsed_doc.word_count,
                "clauses": clauses,
                "risk_assessment": risk_assessment,
                "summary": summary,
                "entities": self.nlp.extract_entities_regex(text),
                "parties": self.nlp.extract_parties(text),
                "dates": self.nlp.extract_dates(text),
                "amounts": self.nlp.extract_amounts(text),
                "obligations": self.nlp.extract_obligations(text)
            }
            
            st.success("Contract analyzed successfully!")
            
        except Exception as e:
            st.error(f"Error processing contract: {str(e)}")
            self.audit_logger.log_event(
                action="Contract processing failed",
                action_type=ActionType.CONTRACT_PARSE,
                success=False,
                error_message=str(e)
            )
    
    def _render_analysis_results(self):
        """Render analysis results"""
        results = st.session_state.analysis_results
        
        if not results:
            return
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Contract Type", results["contract_type"])
        with col2:
            st.metric("Words", f"{results['word_count']:,}")
        with col3:
            risk_level = results["risk_assessment"].overall_level.value
            risk_color = "red" if risk_level in ["high", "critical"] else "orange" if risk_level == "medium" else "green"
            st.metric("Risk Level", risk_level.upper())
        with col4:
            total_risks = len(results["risk_assessment"].risks)
            st.metric("Issues Found", total_risks)
        
        st.divider()
        
        # Tabs for different views
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📝 Summary", "⚠️ Risks", "📋 Clauses", "👥 Parties & Dates", "🔍 Entities"
        ])
        
        with tab1:
            self._render_summary_tab(results)
        
        with tab2:
            self._render_risks_tab(results)
        
        with tab3:
            self._render_clauses_tab(results)
        
        with tab4:
            self._render_parties_tab(results)
        
        with tab5:
            self._render_entities_tab(results)
    
    def _render_summary_tab(self, results):
        """Render summary tab"""
        st.subheader("📝 Executive Summary")
        st.markdown(results["summary"])
        
        # Risk overview
        st.subheader("📊 Risk Overview")
        risk = results["risk_assessment"]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Risk score gauge
            score = risk.overall_score * 100
            st.progress(score / 100)
            st.caption(f"Overall Risk Score: {score:.1f}%")
        
        with col2:
            # Risk breakdown
            summary = risk.risk_summary
            st.write(f"**Risk Breakdown:**")
            st.write(f"- 🔴 Critical: {summary.get('critical', 0)}")
            st.write(f"- 🟠 High: {summary.get('high', 0)}")
            st.write(f"- 🟡 Medium: {summary.get('medium', 0)}")
            st.write(f"- 🟢 Low: {summary.get('low', 0)}")
    
    def _render_risks_tab(self, results):
        """Render risks tab"""
        st.subheader("⚠️ Identified Risks")
        
        risks = results["risk_assessment"].risks
        
        if not risks:
            st.info("No significant risks identified.")
            return
        
        for risk in risks:
            risk_class = f"risk-{risk.level.value}"
            st.markdown(f"""
            <div class="{risk_class}">
                <h4>{risk.title}</h4>
                <p><b>Level:</b> {risk.level.value.upper()}</p>
                <p><b>Description:</b> {risk.description}</p>
                <p><b>Recommendation:</b> {risk.recommendation}</p>
            </div>
            """, unsafe_allow_html=True)
            
            if risk.alternative_clause:
                with st.expander("View Alternative Clause"):
                    st.code(risk.alternative_clause, language="text")
        
        # Missing clauses
        missing = results["risk_assessment"].missing_clauses
        if missing:
            st.subheader("⚠️ Missing Important Clauses")
            for clause in missing:
                st.warning(f"• {clause}")
        
        # Compliance issues
        compliance = results["risk_assessment"].compliance_issues
        if compliance:
            st.subheader("📜 Compliance Considerations")
            for issue in compliance:
                st.info(f"**{issue.get('rule', 'General')}**: {issue.get('description', '')}")
    
    def _render_clauses_tab(self, results):
        """Render clauses tab"""
        st.subheader("📋 Contract Clauses")
        
        clauses = results["clauses"]
        
        for idx, clause in enumerate(clauses):
            with st.expander(f"{idx + 1}. {clause.title}", expanded=False):
                st.markdown(f"**Type:** {clause.clause_type.value}")
                
                # Text preview
                text = clause.text
                if len(text) > 500:
                    text = text[:500] + "..."
                st.markdown(f"**Content:** {text}")
                
                # Sub-clauses
                if clause.sub_clauses:
                    st.markdown("**Sub-clauses:**")
                    for sub in clause.sub_clauses[:3]:
                        st.markdown(f"- {sub.text[:200]}...")
                
                # Risk indicators
                if clause.risk_indicators:
                    st.markdown(f"**Risk Indicators:** {', '.join(clause.risk_indicators)}")
    
    def _render_parties_tab(self, results):
        """Render parties and dates tab"""
        st.subheader("👥 Contract Parties")
        
        parties = results["parties"]
        if parties:
            for party in parties:
                st.markdown(f"""
                - **{party.name}** ({party.role})
                  {f'Address: {party.address}' if party.address else ''}
                """)
        else:
            st.info("No parties identified")
        
        st.divider()
        
        st.subheader("📅 Important Dates")
        dates = results["dates"]
        if dates:
            for date in dates[:10]:
                st.markdown(f"- **{date['type']}**: {date['date']}")
        else:
            st.info("No dates identified")
    
    def _render_entities_tab(self, results):
        """Render entities tab"""
        st.subheader("🔍 Extracted Entities")
        
        entities = results["entities"]
        
        # Financial amounts
        if entities.get("amount"):
            st.markdown("💰 **Financial Amounts:**")
            for amount in entities["amount"][:10]:
                st.code(amount)
        
        # Emails
        if entities.get("email"):
            st.markdown("📧 **Email Addresses:**")
            for email in entities["email"]:
                st.code(email)
        
        # Phone numbers
        if entities.get("phone"):
            st.markdown("📞 **Phone Numbers:**")
            for phone in entities["phone"]:
                st.code(phone)
        
        # PAN numbers
        if entities.get("pan"):
            st.markdown("🆔 **PAN Numbers:**")
            for pan in entities["pan"]:
                st.code(pan)
    
    def page_risk_report(self):
        """Risk report page"""
        st.header("📊 Detailed Risk Report")
        
        if not st.session_state.analysis_results:
            st.warning("Please upload and analyze a contract first.")
            return
        
        results = st.session_state.analysis_results
        risk_report = st.session_state.analysis_results["risk_assessment"]
        
        # Risk score visualization
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            score = risk_report.overall_score * 100
            st.subheader(f"Overall Risk Score: {score:.1f}%")
            st.progress(score / 100)
        
        with col2:
            level = risk_report.overall_level.value
            color = "red" if level in ["high", "critical"] else "orange" if level == "medium" else "green"
            st.subheader("Risk Level")
            st.markdown(f":{color}[**{level.upper()}**]")
        
        with col3:
            st.subheader("Total Issues")
            st.markdown(f"# {len(risk_report.risks)}")
        
        st.divider()
        
        # Detailed risk breakdown
        st.subheader("📋 Risk Breakdown by Category")
        
        categories = {}
        for risk in risk_report.risks:
            cat = risk.category.value
            categories[cat] = categories.get(cat, []) + [risk]
        
        for cat, cat_risks in categories.items():
            with st.expander(f"📁 {cat.upper()} ({len(cat_risks)} risks)"):
                for risk in cat_risks:
                    st.markdown(f"**{risk.title}** ({risk.level.value})")
                    st.write(risk.description)
                    st.info(f"💡 {risk.recommendation}")
                    st.divider()
        
        # Recommendations
        st.divider()
        st.subheader("💡 Recommendations")
        
        for idx, rec in enumerate(risk_report.recommendations):
            st.markdown(f"{idx + 1}. {rec}")
    
    def page_clause_analysis(self):
        """Clause-by-clause analysis page"""
        st.header("📋 Clause-by-Clause Analysis")
        
        if not st.session_state.analysis_results:
            st.warning("Please upload and analyze a contract first.")
            return
        
        results = st.session_state.analysis_results
        clauses = results["clauses"]
        
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            filter_type = st.selectbox("Filter by type", ["All"] + list(set(c.clause_type.value for c in clauses)))
        with col2:
            show_risks_only = st.checkbox("Show only risky clauses")
        
        # Render clauses
        filtered_clauses = clauses
        if filter_type != "All":
            filtered_clauses = [c for c in clauses if c.clause_type.value == filter_type]
        if show_risks_only:
            filtered_clauses = [c for c in filtered_clauses if c.risk_indicators]
        
        for idx, clause in enumerate(filtered_clauses):
            with st.expander(f"{idx + 1}. {clause.title}", expanded=False):
                # Plain language explanation
                st.subheader("Plain Language Explanation")
                explanation = self.analyzer.explain_clause(
                    clause.text[:3000], 
                    clause.clause_type.value
                )
                st.markdown(explanation)
                
                st.divider()
                
                # Original text
                st.markdown("**Original Text:**")
                st.code(clause.text[:1000] + ("..." if len(clause.text) > 1000 else ""))
                
                # Risk indicators
                if clause.risk_indicators:
                    st.markdown("**Risk Indicators:**")
                    for indicator in clause.risk_indicators:
                        st.warning(f"⚠️ {indicator}")
                
                # Entities in clause
                if clause.entities:
                    with st.expander("View Extracted Entities"):
                        st.json(clause.entities)
    
    def page_templates(self):
        """Contract templates page"""
        st.header("📝 Contract Templates")
        
        st.info("Generate standardized, SME-friendly contract templates")
        
        # Template selection
        templates = self.template_generator.get_all_templates()
        template_names = [t.name for t in templates]
        selected_template = st.selectbox("Select Template", template_names)
        
        template = self.template_generator.get_template(selected_template)
        
        if template:
            st.markdown(f"**{template.description}**")
            
            with st.expander("View Template Preview"):
                st.markdown(template.template_text[:1000] + "...")
            
            # Collect field values
            st.subheader("Fill Template Details")
            
            field_values = {}
            
            for field in template.fields:
                if field.field_type == "text":
                    field_values[field.name] = st.text_input(
                        field.label,
                        placeholder=field.placeholder,
                        help=field.help_text
                    )
                elif field.field_type == "number":
                    field_values[field.name] = st.number_input(
                        field.label,
                        value=field.default_value or 0,
                        help=field.help_text
                    )
                elif field.field_type == "date":
                    field_values[field.name] = st.date_input(
                        field.label,
                        help=field.help_text
                    )
                elif field.field_type == "choice":
                    field_values[field.name] = st.selectbox(
                        field.label,
                        field.options,
                        help=field.help_text
                    )
            
            if st.button("Generate Template"):
                try:
                    filled_text = self.template_generator.fill_template(
                        selected_template.replace(" ", "_").lower(),
                        field_values
                    )
                    
                    st.success("Template generated!")
                    
                    # Display filled template
                    with st.expander("View Generated Template"):
                        st.markdown(filled_text)
                    
                    # Download options
                    st.subheader("Download")
                    
                    # Text download
                    st.download_button(
                        "Download as Text",
                        filled_text,
                        file_name=f"{selected_template}_{datetime.now().strftime('%Y%m%d')}.txt",
                        mime="text/plain"
                    )
                    
                    # Log template generation
                    self.audit_logger.log_template_generation(
                        template_name=selected_template,
                        fields_filled=len(field_values)
                    )
                    
                except Exception as e:
                    st.error(f"Error generating template: {str(e)}")
    
    def page_export(self):
        """Export page"""
        st.header("📥 Export Reports")
        
        if not st.session_state.analysis_results:
            st.warning("Please upload and analyze a contract first.")
            return
        
        results = st.session_state.analysis_results
        risk_report = st.session_state.analysis_results["risk_assessment"]
        
        st.subheader("Generate PDF Reports")
        
        col1, col2 = st.columns(2)
        
        with col1:
            include_summary = st.checkbox("Executive Summary", value=True)
            include_risks = st.checkbox("Risk Analysis", value=True)
            include_clauses = st.checkbox("Clause Analysis", value=True)
        
        with col2:
            include_recommendations = st.checkbox("Recommendations", value=True)
            include_compliance = st.checkbox("Compliance Check", value=True)
        
        if st.button("Generate PDF Report"):
            with st.spinner("Generating PDF..."):
                try:
                    clauses_data = [
                        {
                            "title": c.title,
                            "type": c.clause_type.value,
                            "text": c.text[:500],
                            "risk_indicators": c.risk_indicators
                        }
                        for c in results["clauses"]
                    ]
                    
                    filepath = self.pdf_exporter.generate_risk_report(
                        contract_name=results["filename"].replace(".", "_"),
                        risk_assessment=self.risk_assessor.get_risk_report(risk_report),
                        summary=results["summary"] if include_summary else "",
                        clauses=clauses_data if include_clauses else None,
                        recommendations=risk_report.recommendations if include_recommendations else None
                    )
                    
                    # Log export
                    self.audit_logger.log_export(
                        contract_id=results["contract_id"],
                        export_type="risk_report",
                        filename=Path(filepath).name
                    )
                    
                    st.success(f"PDF generated: {filepath}")
                    
                    # Show download button
                    with open(filepath, "rb") as f:
                        pdf_data = f.read()
                    
                    st.download_button(
                        "Download PDF Report",
                        data=pdf_data,
                        file_name=Path(filepath).name,
                        mime="application/pdf"
                    )
                    
                except Exception as e:
                    st.error(f"Error generating PDF: {str(e)}")
        
        # List previous exports
        st.divider()
        st.subheader("Previous Exports")
        
        exports = self.pdf_exporter.list_exports()
        if exports:
            for exp in exports:
                st.markdown(f"- {exp['filename']} ({exp['size']}) - {exp['created']}")
        else:
            st.info("No previous exports")
    
    def page_knowledge_base(self):
        """Knowledge base page"""
        st.header("📚 Knowledge Base")
        
        st.markdown("""
        ### Common Contract Issues for Indian SMEs
        
        #### 🔴 High-Risk Areas
        """)
        
        # Interactive knowledge base
        topic = st.selectbox(
            "Select Topic",
            [
                "Understanding Indemnity Clauses",
                "Termination Rights",
                "Non-Compete Restrictions",
                "IP Assignment Risks",
                "Penalty Clauses",
                "Arbitration & Jurisdiction",
                "Auto-Renewal Traps",
                "Confidentiality Obligations"
            ]
        )
        
        knowledge = {
            "Understanding Indemnity Clauses": """
            **What it is:** An indemnity clause requires one party to compensate the other for losses or damages.
            
            **Risks for SMEs:**
            - Unlimited indemnification exposure
            - Broad scope covering all claims
            - Includes legal fees of the other party
            
            **What to watch for:**
            - "Hold harmless" language
            - "Any and all claims"
            - No cap on liability
            
            **Negotiation Tips:**
            - Cap indemnification at contract value
            - Exclude gross negligence and willful misconduct
            - Require actual loss, not just claims
            """,
            
            "Termination Rights": """
            **What it is:** Conditions under which either party can end the contract.
            
            **Risks for SMEs:**
            - One-sided termination rights
            - Short notice periods
            - Immediate termination for any breach
            
            **What to watch for:**
            - "Terminate at sole discretion"
            - "Without cause" provisions
            - No cure period for breaches
            
            **Negotiation Tips:**
            - Mutual termination rights
            - 30-90 days notice period
            - 15-30 day cure period for breaches
            """,
            
            "Non-Compete Restrictions": """
            **What it is:** Clauses preventing parties from competing during or after the contract.
            
            **Risks for SMEs:**
            - Overly broad geographic scope
            - Long duration restrictions
            - Affects future business opportunities
            
            **What to watch for:**
            - Worldwide restrictions
            - Perpetual non-compete
            - Vague "competing business" definition
            
            **Legal Note:** Under Indian Contract Act, Section 27, non-compete during employment 
            is void. Post-employment restrictions must be reasonable.
            
            **Negotiation Tips:**
            - Limit to specific geography
            - Cap duration at 6-24 months
            - Define competing activities narrowly
            """,
            
            "IP Assignment Risks": """
            **What it is:** Clauses transferring intellectual property rights.
            
            **Risks for SMEs:**
            - Loss of pre-existing IP
            - Broad assignment of all creations
            - Work-for-hire provisions
            
            **What to watch for:**
            - "All intellectual property" language
            - "Work made for hire"
            - Pre-existing IP not excluded
            
            **Negotiation Tips:**
            - Limit to work specifically created under contract
            - Exclude pre-existing IP
            - Retain rights to general know-how
            """
        }
        
        st.markdown(knowledge.get(topic, "Content not available"))
        
        # FAQ Section
        st.divider()
        st.subheader("❓ Frequently Asked Questions")
        
        with st.expander("What should I do if I find high-risk clauses?"):
            st.markdown("""
            1. Document the issue
            2. Consult with a legal professional
            3. Negotiate with the other party
            4. Consider walking away if risks are unacceptable
            """)
        
        with st.expander("Is this tool a replacement for a lawyer?"):
            st.markdown("""
            **No.** This tool is for initial analysis and awareness. 
            It does not constitute legal advice. Always consult with 
            a qualified legal professional before signing contracts.
            """)
        
        with st.expander("How accurate is the risk assessment?"):
            st.markdown("""
            The tool uses advanced NLP techniques to identify common 
            risk patterns. However, it may miss context-specific issues 
            and should not be relied upon as the sole source of legal analysis.
            """)
    
    def page_settings(self):
        """Settings page"""
        st.header("⚙️ Settings")
        
        st.subheader("LLM Configuration")
        
        provider = st.selectbox(
            "LLM Provider",
            ["anthropic", "openai", "mock"],
            help="Select the LLM provider for advanced analysis"
        )
        
        if provider != "mock":
            st.info(f"Using {provider}. Configure API key in environment variables.")
        
        st.subheader("Analysis Settings")
        
        st.checkbox("Enable clause-by-clause analysis", value=True)
        st.checkbox("Extract all entities", value=True)
        st.checkbox("Check Indian law compliance", value=True)
        
        st.subheader("Data & Privacy")
        
        st.info("🔒 Your data is processed locally and is not shared.")
        
        if st.button("Clear Session Data"):
            st.session_state.analysis_results = None
            st.session_state.contract_id = None
            st.success("Session data cleared!")
        
        st.divider()
        
        st.subheader("Audit Log")
        
        stats = self.audit_logger.get_statistics()
        
        st.markdown(f"""
        - **Total Events:** {stats['total_events']}
        - **Successful:** {stats['successful_actions']}
        - **Failed:** {stats['failed_actions']}
        - **Contracts Analyzed:** {stats['unique_contracts']}
        """)


def main():
    """Main entry point"""
    # Initialize app
    app = ContractAnalysisApp()
    
    # Run app
    app.run()


if __name__ == "__main__":
    main()
