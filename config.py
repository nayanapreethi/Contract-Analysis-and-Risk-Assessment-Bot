"""
Configuration settings for the Contract Analysis and Risk Assessment Bot
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
LOGS_DIR = BASE_DIR / "logs"
EXPORTS_DIR = BASE_DIR / "exports"

# Create directories if they don't exist
for dir_path in [DATA_DIR, TEMPLATES_DIR, LOGS_DIR, EXPORTS_DIR]:
    dir_path.mkdir(exist_ok=True)

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic")  # "anthropic" or "openai"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-3-sonnet-20240229")

# NLP Configuration
SPACY_MODEL = "en_core_web_sm"
MAX_TEXT_LENGTH = 100000  # Maximum characters to process

# Contract Types
CONTRACT_TYPES = [
    "Employment Agreement",
    "Vendor Contract",
    "Lease Agreement",
    "Partnership Deed",
    "Service Contract",
    "Non-Disclosure Agreement",
    "Consulting Agreement",
    "Supply Agreement",
    "Franchise Agreement",
    "Joint Venture Agreement",
    "Unknown"
]

# Risk Categories
RISK_CATEGORIES = {
    "penalty_clause": {
        "name": "Penalty Clauses",
        "keywords": ["penalty", "liquidated damages", "fine", "forfeit", "punitive"],
        "weight": 0.15
    },
    "indemnity_clause": {
        "name": "Indemnity Clauses",
        "keywords": ["indemnify", "indemnification", "hold harmless", "defend", "indemnity"],
        "weight": 0.15
    },
    "termination_clause": {
        "name": "Unilateral Termination",
        "keywords": ["terminate at will", "sole discretion", "without cause", "immediate termination"],
        "weight": 0.12
    },
    "arbitration_clause": {
        "name": "Arbitration & Jurisdiction",
        "keywords": ["arbitration", "jurisdiction", "governing law", "dispute resolution", "venue"],
        "weight": 0.10
    },
    "auto_renewal": {
        "name": "Auto-Renewal & Lock-in",
        "keywords": ["auto-renewal", "automatic renewal", "lock-in", "minimum term", "evergreen"],
        "weight": 0.10
    },
    "non_compete": {
        "name": "Non-Compete Clauses",
        "keywords": ["non-compete", "non-competition", "restrictive covenant", "compete"],
        "weight": 0.12
    },
    "ip_transfer": {
        "name": "IP Transfer Clauses",
        "keywords": ["intellectual property", "ip transfer", "assignment of rights", "work for hire", "ownership of work"],
        "weight": 0.12
    },
    "liability_limitation": {
        "name": "Liability Limitation",
        "keywords": ["limitation of liability", "cap on damages", "maximum liability", "exclude liability"],
        "weight": 0.08
    },
    "confidentiality": {
        "name": "Confidentiality",
        "keywords": ["confidential", "non-disclosure", "proprietary information", "trade secret"],
        "weight": 0.06
    }
}

# Risk Score Thresholds
RISK_THRESHOLDS = {
    "low": (0, 0.33),
    "medium": (0.33, 0.66),
    "high": (0.66, 1.0)
}

# Indian Law Compliance Keywords
INDIAN_LAW_COMPLIANCE = {
    "contract_act": {
        "name": "Indian Contract Act, 1872",
        "keywords": ["consideration", "free consent", "lawful object", "competent parties"]
    },
    "stamp_act": {
        "name": "Indian Stamp Act, 1899",
        "keywords": ["stamp duty", "registration", "notarized"]
    },
    "arbitration_act": {
        "name": "Arbitration and Conciliation Act, 1996",
        "keywords": ["arbitration", "conciliation", "arbitral tribunal"]
    },
    "companies_act": {
        "name": "Companies Act, 2013",
        "keywords": ["director", "shareholder", "board resolution"]
    },
    "it_act": {
        "name": "Information Technology Act, 2000",
        "keywords": ["electronic signature", "digital signature", "electronic record"]
    }
}

# Supported Languages
SUPPORTED_LANGUAGES = ["en", "hi"]

# File Upload Settings
ALLOWED_EXTENSIONS = [".pdf", ".docx", ".doc", ".txt"]
MAX_FILE_SIZE_MB = 10

# Audit Log Settings
AUDIT_LOG_FILE = LOGS_DIR / "audit_log.json"
