"""
NLP Utilities for Contract Analysis
Handles text preprocessing, entity extraction, and language detection
"""
import re
import string
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

try:
    import nltk
    from nltk.tokenize import sent_tokenize, word_tokenize
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

try:
    from langdetect import detect, detect_langs
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False


@dataclass
class ExtractedEntity:
    """Represents an extracted named entity"""
    text: str
    label: str
    start: int
    end: int
    confidence: float = 1.0


@dataclass
class ContractParty:
    """Represents a party in the contract"""
    name: str
    role: str  # e.g., "First Party", "Second Party", "Employer", "Employee"
    address: Optional[str] = None
    identifier: Optional[str] = None  # PAN, CIN, etc.


class NLPProcessor:
    """Main NLP processing class for contract analysis"""
    
    def __init__(self, spacy_model: str = "en_core_web_sm"):
        self.nlp = None
        self.spacy_model = spacy_model
        self._initialize_nlp()
        self._initialize_nltk()
        
        # Patterns for entity extraction
        self.patterns = {
            "date": [
                r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',
                r'\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b',
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
                r'\b\d{1,2}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:January|February|March|April|May|June|July|August|September|October|November|December),?\s+\d{4}\b',
            ],
            "amount": [
                r'(?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d{2})?(?:\s*(?:lakhs?|crores?|thousands?))?',
                r'[\d,]+(?:\.\d{2})?\s*(?:Rs\.?|INR|₹|rupees?)',
                r'\$\s*[\d,]+(?:\.\d{2})?(?:\s*(?:million|billion|thousand))?',
                r'(?:USD|EUR|GBP)\s*[\d,]+(?:\.\d{2})?',
            ],
            "duration": [
                r'\b\d+\s*(?:years?|months?|weeks?|days?)\b',
                r'\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:years?|months?|weeks?|days?)\b',
            ],
            "percentage": [
                r'\b\d+(?:\.\d+)?\s*%',
                r'\b\d+(?:\.\d+)?\s*percent\b',
            ],
            "pan": [
                r'\b[A-Z]{5}\d{4}[A-Z]\b',  # Indian PAN format
            ],
            "cin": [
                r'\b[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b',  # Indian CIN format
            ],
            "gstin": [
                r'\b\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d]\b',  # Indian GSTIN format
            ],
            "email": [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
            "phone": [
                r'\b(?:\+91[-\s]?)?[6-9]\d{9}\b',  # Indian mobile
                r'\b\d{2,4}[-\s]?\d{6,8}\b',  # Landline
            ],
        }
        
        # Party identification patterns
        self.party_patterns = [
            r'(?:hereinafter\s+(?:referred\s+to\s+as|called)\s+["\']?)([^"\']+)["\']?',
            r'(?:First\s+Party|Party\s+of\s+the\s+First\s+Part)[:\s]+([^,\n]+)',
            r'(?:Second\s+Party|Party\s+of\s+the\s+Second\s+Part)[:\s]+([^,\n]+)',
            r'(?:Employer|Company|Lessor|Licensor|Vendor|Service\s+Provider)[:\s]+([^,\n]+)',
            r'(?:Employee|Lessee|Licensee|Client|Customer)[:\s]+([^,\n]+)',
        ]
    
    def _initialize_nlp(self):
        """Initialize spaCy NLP model"""
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load(self.spacy_model)
            except OSError:
                # Model not found, try to download
                try:
                    import subprocess
                    subprocess.run(["python", "-m", "spacy", "download", self.spacy_model], check=True)
                    self.nlp = spacy.load(self.spacy_model)
                except Exception:
                    self.nlp = None
    
    def _initialize_nltk(self):
        """Initialize NLTK resources"""
        if NLTK_AVAILABLE:
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt', quiet=True)
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('stopwords', quiet=True)
            try:
                nltk.data.find('tokenizers/punkt_tab')
            except LookupError:
                nltk.download('punkt_tab', quiet=True)
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect the language of the text
        Returns: (language_code, confidence)
        """
        if not LANGDETECT_AVAILABLE:
            return ("en", 0.5)  # Default to English
        
        try:
            langs = detect_langs(text[:5000])  # Use first 5000 chars for detection
            if langs:
                return (langs[0].lang, langs[0].prob)
        except Exception:
            pass
        return ("en", 0.5)
    
    def preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess contract text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        # Remove page numbers and headers/footers patterns
        text = re.sub(r'Page\s+\d+\s+of\s+\d+', '', text, flags=re.IGNORECASE)
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Normalize section numbering
        text = re.sub(r'(\d+)\s*\.\s*(\d+)', r'\1.\2', text)
        
        return text.strip()
    
    def extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text"""
        if NLTK_AVAILABLE:
            try:
                return sent_tokenize(text)
            except Exception:
                pass
        
        # Fallback to simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def extract_entities_spacy(self, text: str) -> List[ExtractedEntity]:
        """Extract named entities using spaCy"""
        entities = []
        
        if self.nlp is None:
            return entities
        
        # Process in chunks if text is too long
        max_length = 100000
        if len(text) > max_length:
            text = text[:max_length]
        
        doc = self.nlp(text)
        
        for ent in doc.ents:
            entities.append(ExtractedEntity(
                text=ent.text,
                label=ent.label_,
                start=ent.start_char,
                end=ent.end_char
            ))
        
        return entities
    
    def extract_entities_regex(self, text: str) -> Dict[str, List[str]]:
        """Extract entities using regex patterns"""
        extracted = {}
        
        for entity_type, patterns in self.patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            extracted[entity_type] = list(set(matches))
        
        return extracted
    
    def extract_parties(self, text: str) -> List[ContractParty]:
        """Extract contract parties from text"""
        parties = []
        
        # Use spaCy for organization extraction
        if self.nlp:
            doc = self.nlp(text[:50000])  # First 50k chars
            orgs = [ent.text for ent in doc.ents if ent.label_ in ["ORG", "PERSON"]]
        else:
            orgs = []
        
        # Use regex patterns for party identification
        for pattern in self.party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                party_name = match.strip()
                if party_name and len(party_name) > 2:
                    # Determine role based on context
                    role = self._determine_party_role(text, party_name)
                    parties.append(ContractParty(name=party_name, role=role))
        
        # Add organizations found by spaCy if not already in parties
        party_names = [p.name.lower() for p in parties]
        for org in orgs[:5]:  # Limit to first 5 organizations
            if org.lower() not in party_names and len(org) > 2:
                parties.append(ContractParty(name=org, role="Party"))
        
        return parties[:10]  # Limit to 10 parties
    
    def _determine_party_role(self, text: str, party_name: str) -> str:
        """Determine the role of a party based on context"""
        # Find context around party name
        pattern = rf'.{{0,100}}{re.escape(party_name)}.{{0,100}}'
        match = re.search(pattern, text, re.IGNORECASE)
        
        if match:
            context = match.group().lower()
            
            role_keywords = {
                "Employer": ["employer", "company", "organization"],
                "Employee": ["employee", "worker", "staff"],
                "Lessor": ["lessor", "landlord", "owner"],
                "Lessee": ["lessee", "tenant", "renter"],
                "Vendor": ["vendor", "supplier", "seller"],
                "Client": ["client", "customer", "buyer", "purchaser"],
                "Service Provider": ["service provider", "contractor"],
                "First Party": ["first party", "party of the first part"],
                "Second Party": ["second party", "party of the second part"],
            }
            
            for role, keywords in role_keywords.items():
                if any(kw in context for kw in keywords):
                    return role
        
        return "Party"
    
    def extract_dates(self, text: str) -> List[Dict[str, str]]:
        """Extract and categorize dates from contract"""
        dates = []
        
        # Extract raw dates
        raw_dates = self.extract_entities_regex(text).get("date", [])
        
        # Categorize dates based on context
        date_contexts = {
            "effective_date": ["effective date", "commencement date", "start date", "begins on"],
            "expiry_date": ["expiry date", "termination date", "end date", "expires on", "valid until"],
            "execution_date": ["executed on", "signed on", "dated", "this agreement is made on"],
            "renewal_date": ["renewal date", "renew on", "renewed"],
        }
        
        for date_str in raw_dates:
            # Find context around the date
            pattern = rf'.{{0,50}}{re.escape(date_str)}.{{0,50}}'
            match = re.search(pattern, text, re.IGNORECASE)
            
            date_type = "general"
            if match:
                context = match.group().lower()
                for dtype, keywords in date_contexts.items():
                    if any(kw in context for kw in keywords):
                        date_type = dtype
                        break
            
            dates.append({
                "date": date_str,
                "type": date_type,
                "context": match.group() if match else ""
            })
        
        return dates
    
    def extract_amounts(self, text: str) -> List[Dict[str, str]]:
        """Extract and categorize monetary amounts"""
        amounts = []
        raw_amounts = self.extract_entities_regex(text).get("amount", [])
        
        amount_contexts = {
            "contract_value": ["contract value", "total value", "consideration", "aggregate"],
            "payment": ["payment", "fee", "charges", "remuneration", "salary", "compensation"],
            "penalty": ["penalty", "liquidated damages", "fine"],
            "deposit": ["deposit", "security", "advance"],
            "limit": ["limit", "cap", "maximum", "not exceed"],
        }
        
        for amount_str in raw_amounts:
            pattern = rf'.{{0,50}}{re.escape(amount_str)}.{{0,50}}'
            match = re.search(pattern, text, re.IGNORECASE)
            
            amount_type = "general"
            if match:
                context = match.group().lower()
                for atype, keywords in amount_contexts.items():
                    if any(kw in context for kw in keywords):
                        amount_type = atype
                        break
            
            amounts.append({
                "amount": amount_str,
                "type": amount_type,
                "context": match.group() if match else ""
            })
        
        return amounts
    
    def extract_obligations(self, text: str) -> Dict[str, List[str]]:
        """
        Extract obligations, rights, and prohibitions from text
        """
        results = {
            "obligations": [],
            "rights": [],
            "prohibitions": []
        }
        
        sentences = self.extract_sentences(text)
        
        obligation_patterns = [
            r'\bshall\b', r'\bmust\b', r'\bwill\b', r'\bagrees?\s+to\b',
            r'\bundertakes?\s+to\b', r'\bobligat(?:ed|ion)\b', r'\brequired\s+to\b'
        ]
        
        right_patterns = [
            r'\bmay\b', r'\bentitled\s+to\b', r'\bright\s+to\b',
            r'\bauthori[sz]ed\s+to\b', r'\bpermitted\s+to\b', r'\boption\s+to\b'
        ]
        
        prohibition_patterns = [
            r'\bshall\s+not\b', r'\bmust\s+not\b', r'\bprohibited\b',
            r'\bforbidden\b', r'\bnot\s+permitted\b', r'\brestricted\s+from\b'
        ]
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            
            # Check for prohibitions first (they often contain "shall not")
            if any(re.search(p, sentence_lower) for p in prohibition_patterns):
                results["prohibitions"].append(sentence)
            elif any(re.search(p, sentence_lower) for p in obligation_patterns):
                results["obligations"].append(sentence)
            elif any(re.search(p, sentence_lower) for p in right_patterns):
                results["rights"].append(sentence)
        
        return results
    
    def get_key_terms(self, text: str, top_n: int = 20) -> List[Tuple[str, int]]:
        """Extract key terms from the contract"""
        if not NLTK_AVAILABLE:
            return []
        
        try:
            # Tokenize and clean
            words = word_tokenize(text.lower())
            stop_words = set(stopwords.words('english'))
            
            # Filter words
            filtered_words = [
                word for word in words
                if word.isalpha() and
                word not in stop_words and
                len(word) > 3
            ]
            
            # Count frequencies
            freq_dist = {}
            for word in filtered_words:
                freq_dist[word] = freq_dist.get(word, 0) + 1
            
            # Sort by frequency
            sorted_terms = sorted(freq_dist.items(), key=lambda x: x[1], reverse=True)
            return sorted_terms[:top_n]
        except Exception:
            return []


class HindiNLPProcessor:
    """NLP processor for Hindi text"""
    
    def __init__(self):
        self.hindi_stopwords = self._load_hindi_stopwords()
    
    def _load_hindi_stopwords(self) -> set:
        """Load Hindi stopwords"""
        # Common Hindi stopwords
        return {
            'का', 'के', 'की', 'को', 'में', 'है', 'हैं', 'था', 'थे', 'थी',
            'और', 'या', 'पर', 'से', 'एक', 'यह', 'वह', 'जो', 'कि', 'इस',
            'उस', 'अपने', 'होगा', 'होगी', 'होंगे', 'करना', 'किया', 'गया',
            'जाएगा', 'जाएगी', 'रहा', 'रही', 'रहे', 'लिए', 'साथ', 'बाद',
            'पहले', 'द्वारा', 'तक', 'भी', 'ही', 'तो', 'अगर', 'जब', 'तब'
        }
    
    def is_hindi(self, text: str) -> bool:
        """Check if text contains Hindi characters"""
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        return bool(hindi_pattern.search(text))
    
    def extract_hindi_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities from Hindi text"""
        entities = {
            "amounts": [],
            "dates": [],
            "parties": []
        }
        
        # Hindi amount patterns
        amount_patterns = [
            r'(?:रु\.?|रुपये?)\s*[\d,]+',
            r'[\d,]+\s*(?:रुपये?|लाख|करोड़)',
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, text)
            entities["amounts"].extend(matches)
        
        # Hindi date patterns
        date_patterns = [
            r'\d{1,2}\s+(?:जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)\s+\d{4}',
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            entities["dates"].extend(matches)
        
        return entities
    
    def transliterate_to_english(self, text: str) -> str:
        """
        Basic transliteration of Hindi to English
        Note: For production, use a proper transliteration library
        """
        # This is a simplified version - in production, use indic-transliteration
        # or Google Translate API
        return text  # Return as-is for now


def create_nlp_processor() -> NLPProcessor:
    """Factory function to create NLP processor"""
    return NLPProcessor()


def create_hindi_processor() -> HindiNLPProcessor:
    """Factory function to create Hindi NLP processor"""
    return HindiNLPProcessor()
