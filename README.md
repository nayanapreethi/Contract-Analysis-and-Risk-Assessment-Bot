# Contract Analysis and Risk Assessment Bot

A GenAI-powered legal assistant designed to help small and medium business owners in India understand complex contracts, identify potential legal risks, and receive actionable advice in plain language.

## 🌟 Features

### Core Capabilities
- **Contract Type Classification**: Automatically identifies contract types (Employment, Vendor, Lease, Partnership, Service, etc.)
- **Clause-by-Clause Analysis**: Extracts and explains each clause in simple business language
- **Risk Assessment**: Identifies and scores potential risks at both clause and contract level
- **Entity Extraction**: Recognizes parties, dates, amounts, obligations, and other key data
- **Plain Language Explanations**: Translates legal jargon into business-friendly terms

### Supported Contract Types
- Employment Agreements
- Vendor/Supply Contracts
- Lease Agreements
- Partnership Deeds
- Service Contracts
- Non-Disclosure Agreements (NDAs)
- Consulting Agreements
- And more...

### Key Functionalities
- ⚠️ **Risk Scoring**: Clause-level and contract-level composite risk scores
- 📝 **Plain Language Summaries**: Easy-to-understand contract overviews
- 🔍 **Unfavorable Term Detection**: Flags problematic clauses
- 💡 **Alternative Clause Suggestions**: Provides negotiation-friendly alternatives
- ✅ **Indian Law Compliance**: Checks for compliance with Indian legal requirements
- 📄 **PDF Export**: Generate professional reports for legal review
- 📝 **Template Generation**: Create standardized SME-friendly contracts
- 🔒 **Confidentiality**: Maintains data privacy with audit trails

### Multilingual Support
- English contract parsing
- Hindi contract support (beta)
- Bilingual glossary generation

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd Contract-Analysis-and-Risk-Assessment-Bot
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLTK data (optional)**
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

5. **Download spaCy model (optional)**
   ```bash
   python -m spacy download en_core_web_sm
   ```

6. **Configure environment variables** (optional for LLM features)
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

### Running the Application

```bash
# Run with Streamlit
streamlit run app.py

# Or use the main entry point
python main.py
```

The application will open in your default web browser at `http://localhost:8501`.

## 📁 Project Structure

```
Contract-Analysis-and-Risk-Assessment-Bot/
├── app.py                    # Main Streamlit application
├── main.py                   # Entry point
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── .env.example             # Environment variables template
│
├── src/
│   ├── __init__.py          # Package initialization
│   ├── nlp_utils.py         # NLP preprocessing and entity extraction
│   ├── document_parser.py    # PDF, DOCX, TXT parsing
│   ├── clause_extractor.py  # Clause extraction and classification
│   ├── risk_assessor.py     # Risk analysis engine
│   ├── llm_analyzer.py       # LLM-based analysis (Claude/GPT)
│   ├── template_generator.py # Contract template generation
│   ├── audit_logger.py       # Audit trail management
│   ├── pdf_exporter.py       # PDF report generation
│   └── multilingual.py       # Hindi/English support
│
├── data/                     # Data storage (created if needed)
├── templates/                # Contract templates (created if needed)
├── logs/                     # Audit logs (created if needed)
└── exports/                  # Generated PDF reports (created if needed)
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```env
# LLM Configuration
LLM_PROVIDER=anthropic  # or "openai" or "mock"
ANTHROPIC_API_KEY=your_anthropic_api_key
OPENAI_API_KEY=your_openai_api_key
LLM_MODEL=claude-3-sonnet-20240229
```

### Using Mock LLM

If you don't have API keys, the system will use a mock LLM provider that provides basic analysis without external API calls.

## 📊 Usage Guide

### 1. Upload a Contract
- Click "📄 Analyze Contract" in the sidebar
- Upload PDF, DOCX, or TXT file
- Wait for processing (varies by file size)

### 2. Review Analysis Results
- **Summary Tab**: Executive overview of the contract
- **Risks Tab**: Detailed risk analysis with recommendations
- **Clauses Tab**: Clause-by-clause breakdown
- **Parties Tab**: Identified parties and important dates
- **Entities Tab**: Extracted financial amounts, contact info, etc.

### 3. Generate Reports
- Navigate to "📥 Export"
- Select report options
- Download PDF report for legal review

### 4. Use Templates
- Navigate to "📝 Templates"
- Select contract type
- Fill in details
- Download generated template

## 🎯 Risk Categories

The system identifies risks in these categories:
- **Financial**: Penalties, unlimited liability, indemnity exposure
- **Legal**: Unfavorable termination, jurisdiction issues
- **Operational**: Auto-renewals, lock-in periods
- **Strategic**: IP transfer, non-compete restrictions
- **Compliance**: Indian law requirements

## 🛡️ Privacy & Security

- **Local Processing**: All document processing happens locally
- **Audit Trail**: Complete activity logging
- **No External Data Sharing**: Your documents are not sent to external services
- **Mock LLM Option**: Works without API keys for sensitive documents

## 📝 Disclaimer

> **This tool is for informational and educational purposes only. It does not constitute legal advice. Always consult with a qualified legal professional before making decisions based on contract analysis.**

## 🔮 Future Enhancements

- Support for additional Indian languages
- Integration with more legal databases
- Mobile application
- API access for developers
- Custom contract templates for specific industries

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ for Indian SMEs**
