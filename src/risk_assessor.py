"""
Risk Assessment Engine
Analyzes contracts for potential legal risks and compliance issues
"""
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from src.clause_extractor import Clause, ClauseType, ClauseExtractor


class RiskLevel(Enum):
    """Risk severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskCategory(Enum):
    """Categories of contract risks"""
    FINANCIAL = "financial"
    LEGAL = "legal"
    OPERATIONAL = "operational"
    COMPLIANCE = "compliance"
    REPUTATIONAL = "reputational"
    STRATEGIC = "strategic"


@dataclass
class RiskItem:
    """Represents a single identified risk"""
    id: str
    title: str
    description: str
    level: RiskLevel
    category: RiskCategory
    clause_id: Optional[str]
    clause_text: Optional[str]
    recommendation: str
    alternative_clause: Optional[str] = None
    score: float = 0.0
    indian_law_reference: Optional[str] = None


@dataclass
class RiskAssessment:
    """Complete risk assessment for a contract"""
    contract_id: str
    assessment_date: datetime
    overall_score: float
    overall_level: RiskLevel
    risks: List[RiskItem] = field(default_factory=list)
    risk_summary: Dict[str, int] = field(default_factory=dict)
    compliance_issues: List[Dict] = field(default_factory=list)
    favorable_clauses: List[str] = field(default_factory=list)
    unfavorable_clauses: List[str] = field(default_factory=list)
    missing_clauses: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class RiskAssessor:
    """Main risk assessment engine"""
    
    def __init__(self):
        self.risk_patterns = self._initialize_risk_patterns()
        self.compliance_rules = self._initialize_compliance_rules()
        self.standard_clauses = self._initialize_standard_clauses()
        
        # Risk weights for different clause types
        self.clause_weights = {
            ClauseType.INDEMNITY: 0.15,
            ClauseType.LIABILITY: 0.15,
            ClauseType.TERMINATION: 0.12,
            ClauseType.PENALTY: 0.12,
            ClauseType.NON_COMPETE: 0.10,
            ClauseType.INTELLECTUAL_PROPERTY: 0.10,
            ClauseType.ARBITRATION: 0.08,
            ClauseType.JURISDICTION: 0.08,
            ClauseType.CONFIDENTIALITY: 0.05,
            ClauseType.RENEWAL: 0.05,
        }
    
    def _initialize_risk_patterns(self) -> Dict:
        """Initialize patterns for risk detection"""
        return {
            "unlimited_indemnity": {
                "patterns": [
                    r'indemnify.*(?:any\s+and\s+all|all\s+claims|without\s+limit)',
                    r'hold\s+harmless.*(?:any|all).*(?:claims|damages|losses)',
                    r'defend.*(?:any|all).*(?:claims|actions|proceedings)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.FINANCIAL,
                "title": "Unlimited Indemnification",
                "description": "The indemnification clause appears to be unlimited in scope, potentially exposing you to significant financial liability.",
                "recommendation": "Negotiate to cap indemnification at a reasonable amount (e.g., contract value or insurance coverage limits).",
                "alternative": "The indemnifying party shall indemnify the other party for direct damages up to a maximum of [X amount] or the total contract value, whichever is lower."
            },
            "unilateral_termination": {
                "patterns": [
                    r'terminate.*(?:at\s+(?:its|their)\s+)?sole\s+discretion',
                    r'terminate.*without\s+(?:cause|reason|notice)',
                    r'terminate.*at\s+any\s+time.*without',
                    r'immediate\s+termination.*without\s+(?:notice|cure)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.OPERATIONAL,
                "title": "Unilateral Termination Rights",
                "description": "One party has the right to terminate without cause or with minimal notice, creating business uncertainty.",
                "recommendation": "Negotiate for mutual termination rights with reasonable notice period (30-90 days) and cure periods for breaches.",
                "alternative": "Either party may terminate this Agreement with [30/60/90] days prior written notice. In case of material breach, the non-breaching party may terminate after providing [15/30] days notice and opportunity to cure."
            },
            "broad_non_compete": {
                "patterns": [
                    r'non[\s-]?compete.*(?:worldwide|global|unlimited)',
                    r'not\s+engage.*(?:any|all).*(?:similar|competing|related)',
                    r'non[\s-]?competition.*(?:perpetual|indefinite)',
                    r'restrict.*(?:any|all).*business.*(?:similar|competing)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.STRATEGIC,
                "title": "Overly Broad Non-Compete",
                "description": "The non-compete clause is excessively broad in scope, geography, or duration, potentially limiting future business opportunities.",
                "recommendation": "Limit non-compete to specific geography, reasonable duration (6-24 months), and directly competing activities only.",
                "alternative": "The party agrees not to engage in directly competing business activities within [specific geography] for a period of [12/18/24] months following termination."
            },
            "automatic_renewal": {
                "patterns": [
                    r'auto(?:matic(?:ally)?)?[\s-]?renew',
                    r'renew\s+automatically',
                    r'evergreen',
                    r'deemed\s+renewed.*unless.*(?:notice|written)'
                ],
                "level": RiskLevel.MEDIUM,
                "category": RiskCategory.OPERATIONAL,
                "title": "Automatic Renewal Clause",
                "description": "Contract automatically renews, which may lock you into unfavorable terms if not actively managed.",
                "recommendation": "Ensure clear notice period for non-renewal (60-90 days) and calendar reminders for review.",
                "alternative": "This Agreement shall renew for successive [one-year] terms unless either party provides written notice of non-renewal at least [60/90] days prior to the end of the then-current term."
            },
            "ip_assignment": {
                "patterns": [
                    r'assign.*(?:all|any).*intellectual\s+property',
                    r'transfer.*ownership.*(?:work|creation|invention)',
                    r'work\s+(?:made\s+)?for\s+hire',
                    r'vest.*(?:all|any).*(?:rights|ip|intellectual)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.STRATEGIC,
                "title": "Broad IP Assignment",
                "description": "The clause assigns broad intellectual property rights, potentially including pre-existing IP or unrelated work.",
                "recommendation": "Limit IP assignment to work specifically created under this contract and exclude pre-existing IP.",
                "alternative": "Intellectual property rights in work specifically created under this Agreement shall vest in [Party]. Pre-existing intellectual property of either party shall remain with its original owner."
            },
            "unlimited_liability": {
                "patterns": [
                    r'unlimited\s+liability',
                    r'liable.*(?:all|any).*damages',
                    r'no\s+(?:cap|limit).*liability',
                    r'full\s+(?:and\s+complete\s+)?liability'
                ],
                "level": RiskLevel.CRITICAL,
                "category": RiskCategory.FINANCIAL,
                "title": "Unlimited Liability Exposure",
                "description": "No cap on liability, exposing you to potentially unlimited financial risk.",
                "recommendation": "Negotiate liability cap at contract value or a multiple thereof, with carve-outs only for gross negligence or willful misconduct.",
                "alternative": "The total liability of either party under this Agreement shall not exceed [the total fees paid/payable under this Agreement] or [X amount], whichever is greater, except for breaches of confidentiality, IP infringement, or gross negligence."
            },
            "exclusive_jurisdiction": {
                "patterns": [
                    r'exclusive\s+jurisdiction.*(?:courts?\s+of|in)',
                    r'sole\s+(?:and\s+exclusive\s+)?venue',
                    r'only.*courts?\s+(?:of|in|at)',
                    r'submit.*exclusive\s+jurisdiction'
                ],
                "level": RiskLevel.MEDIUM,
                "category": RiskCategory.LEGAL,
                "title": "Exclusive Jurisdiction Clause",
                "description": "Disputes must be resolved in a specific jurisdiction, which may be inconvenient or costly.",
                "recommendation": "Negotiate for jurisdiction in your location or mutual agreement on venue.",
                "alternative": "Any disputes shall be subject to the jurisdiction of courts in [your city/state], or as mutually agreed by the parties."
            },
            "penalty_clause": {
                "patterns": [
                    r'penalty\s+of\s+(?:rs\.?|inr|₹)?\s*[\d,]+',
                    r'liquidated\s+damages.*(?:rs\.?|inr|₹)?\s*[\d,]+',
                    r'forfeit.*(?:deposit|amount|payment)',
                    r'pay.*penalty.*(?:breach|default|delay)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.FINANCIAL,
                "title": "Penalty Clause",
                "description": "Significant financial penalties for breach or non-performance.",
                "recommendation": "Ensure penalties are proportionate to actual damages and include cure periods.",
                "alternative": "In case of delay in performance, the defaulting party shall pay liquidated damages of [X]% per week of delay, up to a maximum of [Y]% of the contract value, provided such delay is not due to force majeure or the other party's actions."
            },
            "waiver_of_rights": {
                "patterns": [
                    r'waive.*(?:right|claim|entitlement)',
                    r'forfeit.*(?:right|claim)',
                    r'relinquish.*(?:right|claim)',
                    r'give\s+up.*(?:right|claim)'
                ],
                "level": RiskLevel.MEDIUM,
                "category": RiskCategory.LEGAL,
                "title": "Waiver of Rights",
                "description": "Clause requires waiving certain legal rights or claims.",
                "recommendation": "Review carefully what rights are being waived and ensure they are not fundamental protections.",
                "alternative": "No waiver of any right under this Agreement shall be effective unless in writing and signed by the waiving party."
            },
            "one_sided_amendment": {
                "patterns": [
                    r'(?:may|can)\s+(?:amend|modify|change).*(?:sole|unilateral)',
                    r'(?:amend|modify).*without.*(?:consent|approval)',
                    r'(?:reserve|right).*(?:amend|modify|change).*(?:any\s+time|discretion)'
                ],
                "level": RiskLevel.HIGH,
                "category": RiskCategory.LEGAL,
                "title": "Unilateral Amendment Rights",
                "description": "One party can modify contract terms without the other's consent.",
                "recommendation": "Require mutual written consent for any amendments.",
                "alternative": "This Agreement may only be amended by written instrument signed by both parties."
            }
        }
    
    def _initialize_compliance_rules(self) -> Dict:
        """Initialize Indian law compliance rules"""
        return {
            "stamp_duty": {
                "description": "Contract may require stamp duty payment under Indian Stamp Act, 1899",
                "check_patterns": [
                    r'(?:lease|rent|property|immovable)',
                    r'(?:partnership|share|equity)',
                    r'(?:loan|mortgage|security)'
                ],
                "recommendation": "Ensure proper stamp duty is paid as per state-specific rates to make the contract legally enforceable."
            },
            "registration": {
                "description": "Contract may require registration under Registration Act, 1908",
                "check_patterns": [
                    r'(?:lease|rent).*(?:year|month).*(?:11|twelve|1\s*year)',
                    r'(?:immovable|property|land|building)',
                    r'(?:transfer|sale|conveyance)'
                ],
                "recommendation": "Leases exceeding 11 months and property transfers should be registered with the Sub-Registrar."
            },
            "arbitration_validity": {
                "description": "Arbitration clause should comply with Arbitration and Conciliation Act, 1996",
                "check_patterns": [
                    r'arbitration',
                    r'arbitrator',
                    r'arbitral\s+tribunal'
                ],
                "recommendation": "Ensure arbitration clause specifies: seat of arbitration, number of arbitrators, appointment procedure, and governing rules."
            },
            "non_compete_enforceability": {
                "description": "Non-compete clauses have limited enforceability under Indian Contract Act, 1872 (Section 27)",
                "check_patterns": [
                    r'non[\s-]?compete',
                    r'non[\s-]?competition',
                    r'restraint\s+of\s+trade'
                ],
                "recommendation": "Non-compete clauses during employment are generally void. Post-employment restrictions should be reasonable in scope and duration."
            },
            "penalty_vs_damages": {
                "description": "Indian courts may reduce penalties to reasonable compensation under Section 74 of Indian Contract Act",
                "check_patterns": [
                    r'penalty',
                    r'liquidated\s+damages',
                    r'forfeit'
                ],
                "recommendation": "Ensure penalty amounts are a genuine pre-estimate of damages, not punitive."
            },
            "electronic_signature": {
                "description": "Electronic signatures are valid under IT Act, 2000 but certain documents require physical signatures",
                "check_patterns": [
                    r'electronic\s+signature',
                    r'digital\s+signature',
                    r'e[\s-]?sign'
                ],
                "recommendation": "Verify if the document type allows electronic execution under IT Act, 2000."
            }
        }
    
    def _initialize_standard_clauses(self) -> Dict:
        """Initialize standard clauses that should be present"""
        return {
            "governing_law": {
                "name": "Governing Law",
                "importance": "high",
                "description": "Specifies which jurisdiction's laws govern the contract"
            },
            "dispute_resolution": {
                "name": "Dispute Resolution",
                "importance": "high",
                "description": "Defines how disputes will be resolved"
            },
            "termination": {
                "name": "Termination",
                "importance": "high",
                "description": "Specifies conditions and process for ending the contract"
            },
            "confidentiality": {
                "name": "Confidentiality",
                "importance": "medium",
                "description": "Protects sensitive business information"
            },
            "liability_limitation": {
                "name": "Limitation of Liability",
                "importance": "high",
                "description": "Caps potential financial exposure"
            },
            "force_majeure": {
                "name": "Force Majeure",
                "importance": "medium",
                "description": "Addresses unforeseeable circumstances"
            },
            "notices": {
                "name": "Notices",
                "importance": "low",
                "description": "Specifies how formal communications should be sent"
            },
            "assignment": {
                "name": "Assignment",
                "importance": "medium",
                "description": "Controls transfer of rights and obligations"
            },
            "entire_agreement": {
                "name": "Entire Agreement",
                "importance": "medium",
                "description": "Confirms this is the complete agreement"
            },
            "severability": {
                "name": "Severability",
                "importance": "low",
                "description": "Ensures contract survives if parts are invalid"
            }
        }
    
    def assess(self, clauses: List[Clause], contract_text: str, 
               contract_id: str = "contract_001") -> RiskAssessment:
        """
        Perform comprehensive risk assessment
        
        Args:
            clauses: List of extracted clauses
            contract_text: Full contract text
            contract_id: Unique identifier for the contract
        
        Returns:
            RiskAssessment object
        """
        assessment = RiskAssessment(
            contract_id=contract_id,
            assessment_date=datetime.now(),
            overall_score=0.0,
            overall_level=RiskLevel.LOW
        )
        
        # Analyze each clause for risks
        risk_id = 0
        total_risk_score = 0.0
        
        for clause in clauses:
            clause_risks = self._analyze_clause_risks(clause, risk_id)
            assessment.risks.extend(clause_risks)
            risk_id += len(clause_risks)
            
            # Calculate clause risk contribution
            clause_weight = self.clause_weights.get(clause.clause_type, 0.05)
            clause_risk = sum(r.score for r in clause_risks) * clause_weight
            total_risk_score += clause_risk
            
            # Categorize clause as favorable or unfavorable
            if clause_risks:
                max_risk = max(r.level.value for r in clause_risks)
                if max_risk in ['high', 'critical']:
                    assessment.unfavorable_clauses.append(clause.id)
                    clause.is_favorable = False
            else:
                assessment.favorable_clauses.append(clause.id)
                clause.is_favorable = True
        
        # Check for missing standard clauses
        assessment.missing_clauses = self._check_missing_clauses(clauses)
        
        # Check compliance issues
        assessment.compliance_issues = self._check_compliance(contract_text)
        
        # Calculate overall risk score
        assessment.overall_score = min(1.0, total_risk_score)
        assessment.overall_level = self._calculate_risk_level(assessment.overall_score)
        
        # Generate risk summary
        assessment.risk_summary = self._generate_risk_summary(assessment.risks)
        
        # Generate recommendations
        assessment.recommendations = self._generate_recommendations(assessment)
        
        return assessment
    
    def _analyze_clause_risks(self, clause: Clause, start_id: int) -> List[RiskItem]:
        """Analyze a single clause for risks"""
        risks = []
        text_lower = clause.text.lower()
        
        for risk_key, risk_config in self.risk_patterns.items():
            for pattern in risk_config["patterns"]:
                if re.search(pattern, text_lower):
                    risk = RiskItem(
                        id=f"risk_{start_id + len(risks)}",
                        title=risk_config["title"],
                        description=risk_config["description"],
                        level=risk_config["level"],
                        category=risk_config["category"],
                        clause_id=clause.id,
                        clause_text=clause.text[:500],
                        recommendation=risk_config["recommendation"],
                        alternative_clause=risk_config.get("alternative"),
                        score=self._get_risk_score(risk_config["level"])
                    )
                    risks.append(risk)
                    break  # Only add each risk type once per clause
        
        return risks
    
    def _get_risk_score(self, level: RiskLevel) -> float:
        """Convert risk level to numeric score"""
        scores = {
            RiskLevel.LOW: 0.25,
            RiskLevel.MEDIUM: 0.5,
            RiskLevel.HIGH: 0.75,
            RiskLevel.CRITICAL: 1.0
        }
        return scores.get(level, 0.5)
    
    def _calculate_risk_level(self, score: float) -> RiskLevel:
        """Calculate overall risk level from score"""
        if score < 0.25:
            return RiskLevel.LOW
        elif score < 0.5:
            return RiskLevel.MEDIUM
        elif score < 0.75:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _check_missing_clauses(self, clauses: List[Clause]) -> List[str]:
        """Check for missing standard clauses"""
        missing = []
        
        clause_type_map = {
            "governing_law": [ClauseType.GOVERNING_LAW],
            "dispute_resolution": [ClauseType.DISPUTE_RESOLUTION, ClauseType.ARBITRATION],
            "termination": [ClauseType.TERMINATION],
            "confidentiality": [ClauseType.CONFIDENTIALITY],
            "liability_limitation": [ClauseType.LIABILITY],
            "force_majeure": [ClauseType.FORCE_MAJEURE],
            "notices": [ClauseType.NOTICES],
            "assignment": [ClauseType.ASSIGNMENT],
            "entire_agreement": [ClauseType.ENTIRE_AGREEMENT],
            "severability": [ClauseType.SEVERABILITY]
        }
        
        present_types = {c.clause_type for c in clauses}
        
        for standard_key, standard_info in self.standard_clauses.items():
            required_types = clause_type_map.get(standard_key, [])
            if not any(rt in present_types for rt in required_types):
                if standard_info["importance"] in ["high", "medium"]:
                    missing.append(standard_info["name"])
        
        return missing
    
    def _check_compliance(self, text: str) -> List[Dict]:
        """Check for compliance issues with Indian laws"""
        issues = []
        text_lower = text.lower()
        
        for rule_key, rule_config in self.compliance_rules.items():
            for pattern in rule_config["check_patterns"]:
                if re.search(pattern, text_lower):
                    issues.append({
                        "rule": rule_key,
                        "description": rule_config["description"],
                        "recommendation": rule_config["recommendation"]
                    })
                    break
        
        return issues
    
    def _generate_risk_summary(self, risks: List[RiskItem]) -> Dict[str, int]:
        """Generate summary of risks by level"""
        summary = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for risk in risks:
            summary[risk.level.value] += 1
        
        return summary
    
    def _generate_recommendations(self, assessment: RiskAssessment) -> List[str]:
        """Generate overall recommendations"""
        recommendations = []
        
        # Based on risk level
        if assessment.overall_level == RiskLevel.CRITICAL:
            recommendations.append("⚠️ This contract has critical risks. Strongly recommend legal review before signing.")
        elif assessment.overall_level == RiskLevel.HIGH:
            recommendations.append("⚠️ This contract has significant risks. Consider negotiating key terms before signing.")
        
        # Based on missing clauses
        if assessment.missing_clauses:
            recommendations.append(f"📋 Consider adding missing clauses: {', '.join(assessment.missing_clauses)}")
        
        # Based on compliance issues
        if assessment.compliance_issues:
            recommendations.append("📜 Review compliance requirements for Indian laws mentioned in the assessment.")
        
        # Based on specific risks
        risk_types = {r.title for r in assessment.risks}
        
        if "Unlimited Indemnification" in risk_types:
            recommendations.append("💰 Negotiate caps on indemnification to limit financial exposure.")
        
        if "Unilateral Termination Rights" in risk_types:
            recommendations.append("🔒 Negotiate mutual termination rights with reasonable notice periods.")
        
        if "Broad IP Assignment" in risk_types:
            recommendations.append("💡 Clarify IP ownership and exclude pre-existing intellectual property.")
        
        if "Automatic Renewal Clause" in risk_types:
            recommendations.append("📅 Set calendar reminders for contract renewal review dates.")
        
        return recommendations
    
    def get_risk_report(self, assessment: RiskAssessment) -> Dict:
        """Generate a comprehensive risk report"""
        return {
            "contract_id": assessment.contract_id,
            "assessment_date": assessment.assessment_date.isoformat(),
            "overall_risk": {
                "score": round(assessment.overall_score * 100, 1),
                "level": assessment.overall_level.value,
                "description": self._get_risk_description(assessment.overall_level)
            },
            "risk_summary": assessment.risk_summary,
            "total_risks": len(assessment.risks),
            "risks": [
                {
                    "id": r.id,
                    "title": r.title,
                    "level": r.level.value,
                    "category": r.category.value,
                    "description": r.description,
                    "recommendation": r.recommendation,
                    "alternative_clause": r.alternative_clause
                }
                for r in assessment.risks
            ],
            "compliance_issues": assessment.compliance_issues,
            "missing_clauses": assessment.missing_clauses,
            "favorable_clauses": assessment.favorable_clauses,
            "unfavorable_clauses": assessment.unfavorable_clauses,
            "recommendations": assessment.recommendations
        }
    
    def _get_risk_description(self, level: RiskLevel) -> str:
        """Get description for risk level"""
        descriptions = {
            RiskLevel.LOW: "Contract has minimal risks and is generally favorable.",
            RiskLevel.MEDIUM: "Contract has some risks that should be reviewed.",
            RiskLevel.HIGH: "Contract has significant risks requiring attention.",
            RiskLevel.CRITICAL: "Contract has critical risks. Legal review strongly recommended."
        }
        return descriptions.get(level, "")


def create_risk_assessor() -> RiskAssessor:
    """Factory function to create risk assessor"""
    return RiskAssessor()
