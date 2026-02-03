"""
Clause Extraction and Classification Module
Handles extraction of clauses, sub-clauses, and their classification
"""
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from src.nlp_utils import NLPProcessor, create_nlp_processor


class ClauseType(Enum):
    """Types of contract clauses"""
    DEFINITIONS = "definitions"
    PARTIES = "parties"
    RECITALS = "recitals"
    SCOPE = "scope_of_work"
    PAYMENT = "payment_terms"
    DURATION = "duration_term"
    TERMINATION = "termination"
    CONFIDENTIALITY = "confidentiality"
    INDEMNITY = "indemnity"
    LIABILITY = "liability"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    NON_COMPETE = "non_compete"
    NON_SOLICITATION = "non_solicitation"
    DISPUTE_RESOLUTION = "dispute_resolution"
    ARBITRATION = "arbitration"
    JURISDICTION = "jurisdiction"
    FORCE_MAJEURE = "force_majeure"
    AMENDMENT = "amendment"
    ASSIGNMENT = "assignment"
    NOTICES = "notices"
    SEVERABILITY = "severability"
    ENTIRE_AGREEMENT = "entire_agreement"
    GOVERNING_LAW = "governing_law"
    REPRESENTATIONS = "representations_warranties"
    INSURANCE = "insurance"
    COMPLIANCE = "compliance"
    AUDIT = "audit_rights"
    DATA_PROTECTION = "data_protection"
    RENEWAL = "renewal"
    PENALTY = "penalty"
    GENERAL = "general"


@dataclass
class Clause:
    """Represents a contract clause"""
    id: str
    title: str
    text: str
    clause_type: ClauseType
    start_position: int
    end_position: int
    sub_clauses: List['SubClause'] = field(default_factory=list)
    risk_indicators: List[str] = field(default_factory=list)
    entities: Dict[str, List[str]] = field(default_factory=dict)
    is_favorable: Optional[bool] = None
    plain_language_summary: Optional[str] = None


@dataclass
class SubClause:
    """Represents a sub-clause within a clause"""
    id: str
    text: str
    parent_clause_id: str
    start_position: int
    end_position: int


class ClauseExtractor:
    """Extracts and classifies clauses from contract text"""
    
    def __init__(self):
        self.nlp_processor = create_nlp_processor()
        
        # Clause type keywords for classification
        self.clause_keywords = {
            ClauseType.DEFINITIONS: [
                'definition', 'definitions', 'interpretation', 'meaning',
                'shall mean', 'means', 'defined as'
            ],
            ClauseType.PARTIES: [
                'parties', 'party', 'between', 'first party', 'second party',
                'hereinafter', 'referred to as'
            ],
            ClauseType.RECITALS: [
                'recital', 'whereas', 'background', 'preamble'
            ],
            ClauseType.SCOPE: [
                'scope', 'services', 'deliverables', 'work', 'obligations',
                'responsibilities', 'duties'
            ],
            ClauseType.PAYMENT: [
                'payment', 'compensation', 'fee', 'remuneration', 'salary',
                'consideration', 'price', 'charges', 'invoice'
            ],
            ClauseType.DURATION: [
                'term', 'duration', 'period', 'commencement', 'effective date',
                'validity', 'tenure'
            ],
            ClauseType.TERMINATION: [
                'termination', 'terminate', 'cancellation', 'cancel',
                'end of agreement', 'expiry', 'cessation'
            ],
            ClauseType.CONFIDENTIALITY: [
                'confidential', 'confidentiality', 'non-disclosure', 'nda',
                'proprietary', 'secret', 'private information'
            ],
            ClauseType.INDEMNITY: [
                'indemnify', 'indemnification', 'indemnity', 'hold harmless',
                'defend', 'reimburse'
            ],
            ClauseType.LIABILITY: [
                'liability', 'limitation of liability', 'cap', 'damages',
                'consequential', 'direct damages', 'indirect damages'
            ],
            ClauseType.INTELLECTUAL_PROPERTY: [
                'intellectual property', 'ip', 'copyright', 'trademark',
                'patent', 'ownership', 'work product', 'invention'
            ],
            ClauseType.NON_COMPETE: [
                'non-compete', 'non-competition', 'compete', 'competitive',
                'restriction', 'covenant not to compete'
            ],
            ClauseType.NON_SOLICITATION: [
                'non-solicitation', 'solicit', 'poach', 'hire away',
                'recruit', 'entice'
            ],
            ClauseType.DISPUTE_RESOLUTION: [
                'dispute', 'resolution', 'mediation', 'negotiation',
                'settlement', 'conflict'
            ],
            ClauseType.ARBITRATION: [
                'arbitration', 'arbitrator', 'arbitral', 'tribunal',
                'binding arbitration'
            ],
            ClauseType.JURISDICTION: [
                'jurisdiction', 'venue', 'court', 'forum', 'exclusive jurisdiction'
            ],
            ClauseType.FORCE_MAJEURE: [
                'force majeure', 'act of god', 'unforeseen', 'beyond control',
                'natural disaster', 'pandemic', 'war'
            ],
            ClauseType.AMENDMENT: [
                'amendment', 'modification', 'change', 'alter', 'vary',
                'supplement'
            ],
            ClauseType.ASSIGNMENT: [
                'assignment', 'assign', 'transfer', 'delegate', 'subcontract'
            ],
            ClauseType.NOTICES: [
                'notice', 'notification', 'communication', 'written notice',
                'serve notice'
            ],
            ClauseType.SEVERABILITY: [
                'severability', 'severable', 'invalid', 'unenforceable',
                'void', 'illegal'
            ],
            ClauseType.ENTIRE_AGREEMENT: [
                'entire agreement', 'whole agreement', 'complete agreement',
                'supersedes', 'prior agreements'
            ],
            ClauseType.GOVERNING_LAW: [
                'governing law', 'applicable law', 'governed by', 'laws of',
                'legal framework'
            ],
            ClauseType.REPRESENTATIONS: [
                'representation', 'warranty', 'warrants', 'represents',
                'covenants', 'guarantees'
            ],
            ClauseType.INSURANCE: [
                'insurance', 'insure', 'coverage', 'policy', 'premium'
            ],
            ClauseType.COMPLIANCE: [
                'compliance', 'comply', 'regulation', 'statutory', 'legal requirement'
            ],
            ClauseType.AUDIT: [
                'audit', 'inspection', 'examine', 'review', 'access to records'
            ],
            ClauseType.DATA_PROTECTION: [
                'data protection', 'privacy', 'personal data', 'gdpr',
                'data processing', 'information security'
            ],
            ClauseType.RENEWAL: [
                'renewal', 'renew', 'auto-renewal', 'automatic renewal',
                'extension', 'rollover'
            ],
            ClauseType.PENALTY: [
                'penalty', 'liquidated damages', 'fine', 'forfeit',
                'punitive', 'breach penalty'
            ]
        }
        
        # Section header patterns
        self.section_patterns = [
            # Numbered sections: "1.", "1.1", "1.1.1"
            r'^(\d+(?:\.\d+)*\.?)\s+(.+?)(?:\n|$)',
            # Article format: "ARTICLE 1", "Article I"
            r'^(ARTICLE\s+(?:\d+|[IVX]+))[:\.\s]+(.+?)(?:\n|$)',
            # Section format: "Section 1", "SECTION 1"
            r'^(SECTION\s+\d+)[:\.\s]+(.+?)(?:\n|$)',
            # Clause format: "Clause 1", "CLAUSE 1"
            r'^(CLAUSE\s+\d+)[:\.\s]+(.+?)(?:\n|$)',
            # Lettered sections: "(a)", "(b)", "(i)", "(ii)"
            r'^(\([a-z]\)|\([ivx]+\))\s+(.+?)(?:\n|$)',
            # All caps headers
            r'^([A-Z][A-Z\s]{2,})(?:\n|$)',
        ]
    
    def extract_clauses(self, text: str) -> List[Clause]:
        """
        Extract all clauses from contract text
        
        Args:
            text: Full contract text
        
        Returns:
            List of Clause objects
        """
        clauses = []
        
        # First, try to extract structured sections
        sections = self._extract_sections(text)
        
        if sections:
            for idx, (section_id, title, content, start, end) in enumerate(sections):
                clause_type = self._classify_clause(title, content)
                
                clause = Clause(
                    id=section_id or f"clause_{idx + 1}",
                    title=title,
                    text=content,
                    clause_type=clause_type,
                    start_position=start,
                    end_position=end
                )
                
                # Extract sub-clauses
                clause.sub_clauses = self._extract_sub_clauses(content, clause.id, start)
                
                # Extract entities within clause
                clause.entities = self.nlp_processor.extract_entities_regex(content)
                
                # Identify risk indicators
                clause.risk_indicators = self._identify_risk_indicators(content)
                
                clauses.append(clause)
        else:
            # Fall back to paragraph-based extraction
            clauses = self._extract_by_paragraphs(text)
        
        return clauses
    
    def _extract_sections(self, text: str) -> List[Tuple[str, str, str, int, int]]:
        """
        Extract sections based on headers
        
        Returns:
            List of (section_id, title, content, start_pos, end_pos)
        """
        sections = []
        lines = text.split('\n')
        
        current_section = None
        current_content = []
        current_start = 0
        
        position = 0
        
        for line in lines:
            line_start = position
            position += len(line) + 1  # +1 for newline
            
            # Check if line is a section header
            is_header = False
            section_id = None
            title = None
            
            for pattern in self.section_patterns:
                match = re.match(pattern, line.strip(), re.IGNORECASE)
                if match:
                    groups = match.groups()
                    if len(groups) >= 2:
                        section_id = groups[0].strip()
                        title = groups[1].strip()
                    else:
                        section_id = None
                        title = groups[0].strip()
                    
                    # Validate it's a real header (not too long)
                    if title and len(title) < 100:
                        is_header = True
                        break
            
            if is_header and title:
                # Save previous section
                if current_section:
                    content = '\n'.join(current_content).strip()
                    if content:
                        sections.append((
                            current_section[0],
                            current_section[1],
                            content,
                            current_start,
                            line_start
                        ))
                
                current_section = (section_id, title)
                current_content = []
                current_start = line_start
            else:
                current_content.append(line)
        
        # Add last section
        if current_section and current_content:
            content = '\n'.join(current_content).strip()
            if content:
                sections.append((
                    current_section[0],
                    current_section[1],
                    content,
                    current_start,
                    len(text)
                ))
        
        return sections
    
    def _extract_by_paragraphs(self, text: str) -> List[Clause]:
        """
        Extract clauses by splitting into paragraphs
        Used as fallback when no clear section structure
        """
        clauses = []
        
        # Split by double newlines
        paragraphs = re.split(r'\n\s*\n', text)
        
        position = 0
        for idx, para in enumerate(paragraphs):
            para = para.strip()
            if not para or len(para) < 50:  # Skip very short paragraphs
                position += len(para) + 2
                continue
            
            # Try to extract title from first line
            lines = para.split('\n')
            title = lines[0][:100] if lines else f"Paragraph {idx + 1}"
            
            clause_type = self._classify_clause(title, para)
            
            clause = Clause(
                id=f"para_{idx + 1}",
                title=title,
                text=para,
                clause_type=clause_type,
                start_position=position,
                end_position=position + len(para)
            )
            
            clause.entities = self.nlp_processor.extract_entities_regex(para)
            clause.risk_indicators = self._identify_risk_indicators(para)
            
            clauses.append(clause)
            position += len(para) + 2
        
        return clauses
    
    def _extract_sub_clauses(self, text: str, parent_id: str, 
                             parent_start: int) -> List[SubClause]:
        """Extract sub-clauses from clause text"""
        sub_clauses = []
        
        # Pattern for sub-clauses: (a), (b), (i), (ii), etc.
        pattern = r'(\([a-z]\)|\([ivx]+\)|\d+\.\d+)\s+(.+?)(?=\([a-z]\)|\([ivx]+\)|\d+\.\d+|$)'
        
        matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
        
        for idx, match in enumerate(matches):
            sub_clause = SubClause(
                id=f"{parent_id}_sub_{idx + 1}",
                text=match.group(2).strip(),
                parent_clause_id=parent_id,
                start_position=parent_start + match.start(),
                end_position=parent_start + match.end()
            )
            sub_clauses.append(sub_clause)
        
        return sub_clauses
    
    def _classify_clause(self, title: str, content: str) -> ClauseType:
        """
        Classify a clause based on its title and content
        """
        combined_text = f"{title} {content}".lower()
        
        # Score each clause type
        scores = {}
        for clause_type, keywords in self.clause_keywords.items():
            score = sum(1 for kw in keywords if kw.lower() in combined_text)
            if score > 0:
                scores[clause_type] = score
        
        if scores:
            # Return the type with highest score
            return max(scores, key=scores.get)
        
        return ClauseType.GENERAL
    
    def _identify_risk_indicators(self, text: str) -> List[str]:
        """Identify risk indicators in clause text"""
        indicators = []
        text_lower = text.lower()
        
        risk_patterns = {
            "unilateral_termination": [
                r'terminate\s+at\s+(?:its\s+)?sole\s+discretion',
                r'terminate\s+without\s+cause',
                r'terminate\s+at\s+any\s+time',
                r'immediate\s+termination'
            ],
            "unlimited_liability": [
                r'unlimited\s+liability',
                r'full\s+liability',
                r'all\s+damages'
            ],
            "broad_indemnity": [
                r'indemnify.*any\s+and\s+all',
                r'hold\s+harmless.*all\s+claims',
                r'defend.*all\s+losses'
            ],
            "automatic_renewal": [
                r'auto(?:matic(?:ally)?)?[\s-]?renew',
                r'evergreen',
                r'renew\s+automatically'
            ],
            "non_compete_broad": [
                r'non[\s-]?compete.*(?:worldwide|global|any\s+business)',
                r'not\s+engage\s+in\s+any\s+(?:similar|competing)'
            ],
            "ip_assignment": [
                r'assign.*all.*intellectual\s+property',
                r'transfer.*ownership.*work\s+product',
                r'work\s+for\s+hire'
            ],
            "exclusive_jurisdiction": [
                r'exclusive\s+jurisdiction',
                r'sole\s+venue',
                r'only\s+courts?\s+of'
            ],
            "waiver_of_rights": [
                r'waive.*right',
                r'forfeit.*claim',
                r'relinquish.*entitlement'
            ],
            "penalty_clause": [
                r'penalty\s+of',
                r'liquidated\s+damages',
                r'forfeit.*deposit'
            ],
            "lock_in_period": [
                r'lock[\s-]?in\s+period',
                r'minimum\s+term',
                r'cannot\s+terminate\s+before'
            ]
        }
        
        for indicator_type, patterns in risk_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    indicators.append(indicator_type)
                    break
        
        return list(set(indicators))
    
    def get_clause_summary(self, clause: Clause) -> Dict:
        """Get a summary of a clause"""
        return {
            "id": clause.id,
            "title": clause.title,
            "type": clause.clause_type.value,
            "text_preview": clause.text[:200] + "..." if len(clause.text) > 200 else clause.text,
            "sub_clause_count": len(clause.sub_clauses),
            "risk_indicators": clause.risk_indicators,
            "entities": clause.entities,
            "is_favorable": clause.is_favorable
        }


class ContractClassifier:
    """Classifies the type of contract"""
    
    def __init__(self):
        self.contract_patterns = {
            "Employment Agreement": [
                'employment', 'employee', 'employer', 'salary', 'designation',
                'probation', 'working hours', 'leave', 'termination of employment'
            ],
            "Vendor Contract": [
                'vendor', 'supplier', 'supply', 'purchase order', 'delivery',
                'goods', 'materials', 'procurement'
            ],
            "Lease Agreement": [
                'lease', 'lessor', 'lessee', 'rent', 'premises', 'tenant',
                'landlord', 'security deposit', 'rental'
            ],
            "Partnership Deed": [
                'partnership', 'partner', 'profit sharing', 'capital contribution',
                'partnership firm', 'mutual consent'
            ],
            "Service Contract": [
                'service', 'services', 'service provider', 'client',
                'deliverables', 'milestone', 'service level'
            ],
            "Non-Disclosure Agreement": [
                'non-disclosure', 'nda', 'confidential information',
                'disclosing party', 'receiving party', 'proprietary'
            ],
            "Consulting Agreement": [
                'consultant', 'consulting', 'advisory', 'professional services',
                'engagement', 'retainer'
            ],
            "Supply Agreement": [
                'supply', 'supplier', 'buyer', 'goods', 'quantity',
                'delivery schedule', 'purchase'
            ],
            "Franchise Agreement": [
                'franchise', 'franchisor', 'franchisee', 'royalty',
                'territory', 'brand', 'trademark license'
            ],
            "Joint Venture Agreement": [
                'joint venture', 'jv', 'venture', 'collaboration',
                'joint enterprise', 'profit sharing'
            ]
        }
    
    def classify(self, text: str) -> Tuple[str, float]:
        """
        Classify the contract type
        
        Returns:
            (contract_type, confidence_score)
        """
        text_lower = text.lower()
        scores = {}
        
        for contract_type, keywords in self.contract_patterns.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            scores[contract_type] = score
        
        if not scores or max(scores.values()) == 0:
            return ("Unknown", 0.0)
        
        best_type = max(scores, key=scores.get)
        max_score = scores[best_type]
        total_keywords = len(self.contract_patterns[best_type])
        confidence = min(1.0, max_score / (total_keywords * 0.5))
        
        return (best_type, confidence)


def create_clause_extractor() -> ClauseExtractor:
    """Factory function to create clause extractor"""
    return ClauseExtractor()


def create_contract_classifier() -> ContractClassifier:
    """Factory function to create contract classifier"""
    return ContractClassifier()
