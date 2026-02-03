"""
Multilingual Support Module
Handles English and Hindi contract processing
"""
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

try:
    from langdetect import detect, detect_langs, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False


@dataclass
class MultilingualText:
    """Represents text with detected language information"""
    original: str
    language: str
    confidence: float
    normalized: Optional[str] = None
    is_hindi: bool = False


class MultilingualProcessor:
    """Processor for multilingual contract support"""
    
    # Hindi keywords for legal context
    HINDI_LEGAL_KEYWORDS = {
        # Parties
        "पक्ष": "party",
        "प्रथम पक्ष": "first party",
        "द्वितीय पक्ष": "second party",
        "किरायेदार": "tenant",
        "मालिक": "owner",
        "विक्रेता": "seller",
        "खरीदार": "buyer",
        
        # Contract terms
        "अनुबंध": "contract",
        "समझौता": "agreement",
        "नियम एवं शर्तें": "terms and conditions",
        "धारा": "section",
        "खंड": "clause",
        
        # Financial
        "राशि": "amount",
        "भुगतान": "payment",
        "किराया": "rent",
        "जमा": "deposit",
        "शुल्क": "fee",
        
        # Actions
        "भंग": "breach",
        "समाप्ति": "termination",
        "नवीनीकरण": "renewal",
        "हस्ताक्षर": "signature",
        
        # Time
        "तिथि": "date",
        "अवधि": "period",
        "वर्ष": "year",
        "महीना": "month",
        "दिन": "day",
    }
    
    def __init__(self):
        self._load_translation_maps()
    
    def _load_translation_maps(self):
        """Load Hindi to English translation mappings"""
        self.hindi_to_english = self.HINDI_LEGAL_KEYWORDS.copy()
        
        # Common Hindi phrases
        self.common_phrases = {
            "निम्नलिखित": "the following",
            "के द्वारा": "by",
            "के बीच": "between",
            "उपरोक्त": "aforesaid",
            "अर्थात": "that is",
            "इस प्रकार": "thus",
            "प्रत्येक": "each",
            "सभी": "all",
            "कोई": "any",
            "नहीं": "no/not",
            "हाँ": "yes",
            "कृपया": "please",
            "धन्यवाद": "thank you",
        }
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect the language of text
        
        Returns:
            Tuple of (language_code, confidence)
        """
        if not LANGDETECT_AVAILABLE:
            # Fallback: check for Hindi characters
            if self._has_hindi_characters(text):
                return ("hi", 0.9)
            return ("en", 0.5)
        
        try:
            langs = detect_langs(text[:2000])  # Use first 2000 chars
            if langs:
                return (langs[0].lang, langs[0].prob)
        except LangDetectException:
            pass
        
        # Fallback detection
        if self._has_hindi_characters(text):
            return ("hi", 0.8)
        return ("en", 0.5)
    
    def _has_hindi_characters(self, text: str) -> bool:
        """Check if text contains Hindi characters"""
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        return bool(hindi_pattern.search(text))
    
    def is_mixed_language(self, text: str) -> bool:
        """Check if text contains mixed Hindi and English"""
        has_hindi = self._has_hindi_characters(text)
        has_english = bool(re.search(r'[a-zA-Z]', text))
        return has_hindi and has_english
    
    def process_text(self, text: str) -> MultilingualText:
        """
        Process text and return language information
        
        Args:
            text: Input text
        
        Returns:
            MultilingualText object with language info
        """
        lang, confidence = self.detect_language(text)
        is_hindi = lang == "hi" or self._has_hindi_characters(text)
        
        normalized = None
        if is_hindi:
            normalized = self._normalize_hindi_to_english(text)
        
        return MultilingualText(
            original=text,
            language=lang,
            confidence=confidence,
            normalized=normalized,
            is_hindi=is_hindi
        )
    
    def _normalize_hindi_to_english(self, text: str) -> str:
        """
        Normalize Hindi text to English (basic transliteration)
        
        Note: This is a simplified normalization. For production, 
        use a proper translation/transliteration library.
        """
        normalized = text
        
        # Replace common Hindi phrases
        for hindi, english in self.common_phrases.items():
            normalized = normalized.replace(hindi, english)
        
        # Replace legal keywords
        for hindi, english in self.hindi_to_english.items():
            normalized = normalized.replace(hindi, english)
        
        return normalized
    
    def extract_hindi_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities from Hindi text"""
        entities = {
            "hindi_amounts": [],
            "hindi_dates": [],
            "hindi_parties": [],
            "mixed_terms": []
        }
        
        # Hindi number patterns
        hindi_numbers = {
            "एक": "1", "द्वि": "2", "तीन": "3", "चार": "4", "पाँच": "5",
            "छह": "6", "सात": "7", "आठ": "8", "नौ": "9", "दस": "10",
            "बीस": "20", "तीस": "30", "चालीस": "40", "पचास": "50",
            "सौ": "100", "हज़ार": "1000", "लाख": "100000", "करोड़": "10000000"
        }
        
        # Extract amounts
        amount_patterns = [
            r'(?:रु\.?|रुपये?|₹)\s*[\d,' + ''.join(hindi_numbers.keys()) + r'\s]+',
            r'[\d,' + ''.join(hindi_numbers.keys()) + r'\s]+(?:\s*(?:रुपये?|रु\.?|₹))?'
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, text)
            entities["hindi_amounts"].extend(matches)
        
        # Extract Hindi dates
        date_patterns = [
            r'\d{1,2}\s*(?:जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)\s*\d{4}',
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            entities["hindi_dates"].extend(matches)
        
        # Extract party references
        party_patterns = [
            r'(प्रथम|द्वितीय|तृतीय)\s*पक्ष',
            r'(किरायेदार|मालिक|विक्रेता|खरीदार|उधारकर्ता|ऋणदाता)',
        ]
        
        for pattern in party_patterns:
            matches = re.findall(pattern, text)
            entities["hindi_parties"].extend(matches)
        
        # Find mixed terms
        mixed_pattern = r'[a-zA-Z]+[\s]+[\u0900-\u097F]+|[\u0900-\u097F]+[\s]+[a-zA-Z]+'
        matches = re.findall(mixed_pattern, text)
        entities["mixed_terms"] = list(set(matches))
        
        return entities
    
    def create_bilingual_glossary(self, text: str) -> Dict[str, str]:
        """
        Create a glossary of Hindi-English term mappings
        
        Args:
            text: Hindi/English mixed text
        
        Returns:
            Dictionary mapping Hindi terms to English equivalents
        """
        glossary = {}
        
        for hindi, english in self.hindi_to_english.items():
            if hindi in text:
                glossary[hindi] = english
        
        # Add common phrases
        for hindi, english in self.common_phrases.items():
            if hindi in text:
                glossary[hindi] = english
        
        return glossary
    
    def generate_hindi_summary_prompt(self, text: str, summary: str) -> str:
        """Generate a prompt for Hindi summary if needed"""
        return f"""
The following contract text contains Hindi/mixed language content.

CONTRACT TEXT (Hindi/English):
{text[:3000]}

SUMMARY (English):
{summary}

Please provide a summary in simple Hindi that a business owner can understand.
Focus on:
1. Contract type
2. Main parties
3. Key obligations
4. Important dates
5. Potential risks
6. Recommendations

Write in simple Hindi, avoiding complex legal terminology.
"""


class ContractBilingualizer:
    """Convert contract terms to bilingual format"""
    
    def __init__(self):
        self.processor = MultilingualProcessor()
    
    def bilingualize_clause(self, clause_text: str) -> Dict:
        """
        Create a bilingual version of a clause
        
        Returns:
            Dictionary with original, normalized, and glossary
        """
        processed = self.processor.process_text(clause_text)
        
        glossary = {}
        if processed.is_hindi:
            glossary = self.processor.create_bilingual_glossary(clause_text)
        
        return {
            "original": clause_text,
            "is_hindi": processed.is_hindi,
            "language": processed.language,
            "normalized": processed.normalized,
            "glossary": glossary,
            "entities": self.processor.extract_hindi_entities(clause_text) if processed.is_hindi else {}
        }
    
    def explain_clause_bilingual(self, clause_text: str, explanation: str) -> str:
        """Generate bilingual explanation"""
        processed = self.processor.process_text(clause_text)
        
        if not processed.is_hindi:
            return explanation
        
        # For Hindi contracts, provide explanation in English with Hindi glossary
        glossary = self.processor.create_bilingual_glossary(clause_text)
        
        result = explanation + "\n\n**हिंदी शब्दावली (Hindi Glossary):**\n"
        for term, translation in glossary.items():
            result += f"- {term}: {translation}\n"
        
        return result


def create_multilingual_processor() -> MultilingualProcessor:
    """Factory function to create multilingual processor"""
    return MultilingualProcessor()


def create_bilingualizer() -> ContractBilingualizer:
    """Factory function to create bilingualizer"""
    return ContractBilingualizer()
