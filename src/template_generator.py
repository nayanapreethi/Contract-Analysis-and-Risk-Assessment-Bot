"""
Contract Template Generator
Generates standardized SME-friendly contract templates
"""
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from config import CONTRACT_TYPES


class TemplateCategory(Enum):
    """Template categories"""
    EMPLOYMENT = "employment"
    VENDOR = "vendor"
    LEASE = "lease"
    PARTNERSHIP = "partnership"
    SERVICE = "service"
    NDA = "nda"
    CONSULTING = "consulting"
    GENERAL = "general"


@dataclass
class TemplateField:
    """Represents a fillable field in a template"""
    name: str
    label: str
    field_type: str  # text, date, number, choice
    required: bool = True
    default_value: Any = None
    options: List[str] = field(default_factory=list)
    placeholder: str = ""
    help_text: str = ""


@dataclass
class ContractTemplate:
    """Represents a contract template"""
    name: str
    category: TemplateCategory
    description: str
    fields: List[TemplateField]
    template_text: str
    is_biased: bool = False  # If True, contains unfavorable terms to watch for
    notes: List[str] = field(default_factory=list)


class TemplateGenerator:
    """Generates and manages contract templates"""
    
    def __init__(self):
        self.templates = self._initialize_templates()
    
    def _initialize_templates(self) -> Dict[str, ContractTemplate]:
        """Initialize template library"""
        return {
            "employment_agreement": self._create_employment_template(),
            "vendor_contract": self._create_vendor_template(),
            "lease_agreement": self._create_lease_template(),
            "partnership_deed": self._create_partnership_template(),
            "service_contract": self._create_service_template(),
            "nda": self._create_nda_template(),
            "consulting_agreement": self._create_consulting_template(),
        }
    
    def _create_employment_template(self) -> ContractTemplate:
        """Create employment agreement template"""
        fields = [
            TemplateField("employer_name", "Employer Name", "text", True, placeholder="Company Name"),
            TemplateField("employer_address", "Employer Address", "text", True),
            TemplateField("employee_name", "Employee Name", "text", True),
            TemplateField("employee_address", "Employee Address", "text", True),
            TemplateField("designation", "Designation/Position", "text", True),
            TemplateField("joining_date", "Joining Date", "date", True),
            TemplateField("salary", "Monthly Salary (₹)", "number", True),
            TemplateField("probation_period", "Probation Period (months)", "number", True, default_value=3),
            TemplateField("notice_period", "Notice Period (days)", "number", True, default_value=30),
            TemplateField("work_location", "Work Location", "text", True),
        ]
        
        template = """EMPLOYMENT AGREEMENT

This Employment Agreement ("Agreement") is made on {{effective_date}} between:

**FIRST PARTY (EMPLOYER):**
{{employer_name}}
Address: {{employer_address}}
(Hereinafter referred to as "the Company")

**SECOND PARTY (EMPLOYER):**
{{employee_name}}
Address: {{employee_address}}
(Hereinafter referred to as "the Employee")

**RECITALS**

WHEREAS, the Company is engaged in [brief description of business] and desires to employ the Employee as {{designation}}; and

WHEREAS, the Employee has agreed to accept such employment on the terms and conditions set forth herein;

NOW, THEREFORE, the parties agree as follows:

**1. POSITION AND DUTIES**
1.1 The Company hereby employs the Employee as {{designation}}.
1.2 The Employee's primary duties shall include:
   - [List key responsibilities]
   - [List key responsibilities]
   - [List key responsibilities]

**2. WORKING HOURS AND LOCATION**
2.1 The Employee shall work at {{work_location}}.
2.2 Working hours shall be as per company policy.

**3. PROBATION**
3.1 The Employee shall be on probation for a period of {{probation_period}} months.
3.2 Upon successful completion of probation, confirmation shall be at the Company's discretion.

**4. COMPENSATION**
4.1 The Employee shall be entitled to a monthly salary of ₹{{salary}}.
4.2 Salary shall be paid on the last working day of each month.
4.3 Deductions as per law shall be made from the salary.

**5. LEAVE AND BENEFITS**
5.1 The Employee shall be entitled to [X] days of paid leave per year.
5.2 Other benefits as per company policy shall apply.

**6. CONFIDENTIALITY**
6.1 The Employee agrees to keep all company information confidential.
6.2 This obligation shall survive termination of employment.

**7. TERMINATION**
7.1 Either party may terminate this Agreement by giving {{notice_period}} days' written notice.
7.2 The Company may terminate without notice for:
   - Misconduct
   - Breach of agreement
   - Gross negligence

**8. NON-COMPETE**
8.1 [ ] Include non-compete clause
8.2 [ ] Do not include non-compete clause

**9. GOVERNING LAW**
This Agreement shall be governed by the laws of India.

**10. DISPUTE RESOLUTION**
Any disputes shall be resolved through mutual discussion. Failing that, through appropriate legal channels.

IN WITNESS WHEREOF, the parties have executed this Agreement on the date first above written.

__________________________
{{employer_name}}

__________________________
{{employee_name}}

Date: ________________"""

        return ContractTemplate(
            name="Employment Agreement",
            category=TemplateCategory.EMPLOYMENT,
            description="Standard employment agreement suitable for SMEs in India",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Review appointment letter terms",
                "Ensure PF and ESI compliance",
                "Verify appointment in writing"
            ]
        )
    
    def _create_vendor_template(self) -> ContractTemplate:
        """Create vendor/supply contract template"""
        fields = [
            TemplateField("buyer_name", "Buyer Name", "text", True, placeholder="Company Name"),
            TemplateField("buyer_address", "Buyer Address", "text", True),
            TemplateField("vendor_name", "Vendor Name", "text", True),
            TemplateField("vendor_address", "Vendor Address", "text", True),
            TemplateField("contract_value", "Contract Value (₹)", "number", True),
            TemplateField("delivery_date", "Delivery Date", "date", True),
            TemplateField("payment_terms", "Payment Terms", "choice", True, 
                         options=["Net 30", "Net 45", "Net 60", "50% advance", "100% advance"]),
        ]
        
        template = """VENDOR/SUPPLY AGREEMENT

This Vendor Agreement ("Agreement") is made on {{effective_date}} between:

**BUYER:**
{{buyer_name}}
Address: {{buyer_address}}
(Hereinafter referred to as "the Buyer")

**VENDOR:**
{{vendor_name}}
Address: {{vendor_address}}
(Hereinafter referred to as "the Vendor")

**1. SCOPE OF SUPPLY**
1.1 The Vendor agrees to supply the following goods:
   - [Item description]
   - [Item description]
1.2 Specifications: [Detailed specifications]

**2. DELIVERY**
2.1 Delivery Date: {{delivery_date}}
2.2 Delivery Location: {{buyer_address}}
2.3 Late delivery: Vendor shall notify Buyer of any delays immediately.

**3. PAYMENT**
3.1 Total Contract Value: ₹{{contract_value}}
3.2 Payment Terms: {{payment_terms}}
3.3 Payment shall be made within [X] days of invoice date.

**4. QUALITY GUARANTEE**
4.1 Goods shall conform to agreed specifications.
4.2 Defective goods shall be replaced within [X] days at Vendor's cost.

**5. TERMINATION**
5.1 Either party may terminate with [X] days written notice.
5.2 Immediate termination for breach or fraud.

**6. LIMITATION OF LIABILITY**
6.1 Vendor's liability limited to contract value.
6.2 No liability for indirect/consequential damages.

**7. GOVERNING LAW**
This Agreement governed by laws of India.

**8. DISPUTE RESOLUTION**
Arbitration as per Arbitration and Conciliation Act, 1996.

Signed:

__________________________
Buyer

__________________________
Vendor

Date: ________________"""

        return ContractTemplate(
            name="Vendor/Supply Agreement",
            category=TemplateCategory.VENDOR,
            description="Standard vendor/supply contract for goods procurement",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Verify vendor credentials before signing",
                "Include quality specifications",
                "Specify delivery penalties if needed"
            ]
        )
    
    def _create_lease_template(self) -> ContractTemplate:
        """Create lease agreement template"""
        fields = [
            TemplateField("landlord_name", "Landlord Name", "text", True),
            TemplateField("landlord_address", "Landlord Address", "text", True),
            TemplateField("tenant_name", "Tenant Name", "text", True),
            TemplateField("tenant_address", "Tenant Address", "text", True),
            TemplateField("property_address", "Property Address", "text", True),
            TemplateField("monthly_rent", "Monthly Rent (₹)", "number", True),
            TemplateField("security_deposit", "Security Deposit (₹)", "number", True),
            TemplateField("lease_term", "Lease Term (months)", "number", True, default_value=12),
            TemplateField("notice_period", "Notice Period (months)", "number", True, default_value=2),
        ]
        
        template = """LEASE AGREEMENT

This Lease Agreement ("Agreement") is made on {{effective_date}} between:

**LANDLORD:**
{{landlord_name}}
Address: {{landlord_address}}
(Hereinafter referred to as "the Landlord")

**TENANT:**
{{tenant_name}}
Address: {{tenant_address}}
(Hereinafter referred to as "the Tenant")

**PROPERTY:**
Address: {{property_address}}

**1. LEASE TERM**
1.1 The lease shall be for a period of {{lease_term}} months.
1.2 Commencement Date: [Date]

**2. RENT**
2.1 Monthly Rent: ₹{{monthly_rent}}
2.2 Rent due on: [1st of each month]
2.3 Rent increase: Maximum [X]% per year

**3. SECURITY DEPOSIT**
3.1 Deposit Amount: ₹{{security_deposit}}
3.2 Deposit refund: Within [X] days of vacation

**4. USE OF PREMISES**
4.1 Premises shall be used for [commercial/office/residential] purposes only.
4.2 No illegal activities on premises.

**5. MAINTENANCE**
5.1 Tenant to maintain premises in good condition.
5.2 Landlord responsible for structural repairs.

**6. TERMINATION**
6.1 Either party may terminate with {{notice_period}} months' notice.
6.2 Tenant may be evicted for non-payment or violation.

**7. RENEWAL**
7.1 This Agreement may be renewed on mutual agreement.
7.2 [X] months' notice required for renewal discussions.

**8. GOVERNING LAW**
Governed by Indian Contract Act and local rent control laws.

Signed:

__________________________
Landlord

__________________________
Tenant

Date: ________________"""

        return ContractTemplate(
            name="Lease Agreement",
            category=TemplateCategory.LEASE,
            description="Standard commercial/residential lease agreement",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Check property ownership before signing",
                "Verify building approvals if commercial",
                "Consider registration for >11 month leases"
            ]
        )
    
    def _create_partnership_template(self) -> ContractTemplate:
        """Create partnership deed template"""
        fields = [
            TemplateField("firm_name", "Firm Name", "text", True),
            TemplateField("partner1_name", "Partner 1 Name", "text", True),
            TemplateField("partner2_name", "Partner 2 Name", "text", True),
            TemplateField("partners_address", "Partners Address", "text", True),
            TemplateField("capital_contribution", "Total Capital (₹)", "number", True),
            TemplateField("profit_ratio", "Profit Sharing Ratio", "text", True, 
                         placeholder="e.g., 50:50 or 60:40"),
            TemplateField("business_address", "Business Address", "text", True),
        ]
        
        template = """PARTNERSHIP DEED

This Partnership Deed is made on {{effective_date}} between:

**PARTIES:**
1. {{partner1_name}}, Son/Daughter of [Father's Name], R/O [Address]
2. {{partner2_name}}, Son/Daughter of [Father's Name], R/O [Address]

**1. FIRM NAME**
1.1 The partnership firm shall be known as "{{firm_name}}".
1.2 All business shall be conducted under this name.

**2. PRINCIPAL PLACE OF BUSINESS**
2.1 Address: {{business_address}}

**3. CAPITAL**
3.1 Total Capital: ₹{{capital_contribution}}
3.2 Capital contributions:
   - Partner 1: ₹[Amount] ([X]%)
   - Partner 2: ₹[Amount] ([Y]%)

**4. PROFIT AND LOSS**
4.1 Profits and losses shared in ratio: {{profit_ratio}}
4.2 Accounts to be maintained properly.

**5. MANAGEMENT**
5.1 All partners have equal rights in management.
5.2 Major decisions require consent of all partners.

**6. DUTIES OF PARTNERS**
6.1 Devote full time to business.
6.2 Not to engage in competing business.
6.3 Maintain proper books of accounts.

**7. WITHDRAWAL AND ADMISSION**
7.1 New partner requires consent of all existing partners.
7.2 Withdrawal as per mutual agreement.

**8. DISSOLUTION**
8.1 Dissolution as per Partnership Act, 1932.
8.2 Notice to Registrar of Firms required.

**9. GOVERNING LAW**
Governed by Indian Partnership Act, 1932.

Signed:

__________________________
Partner 1

__________________________
Partner 2

Date: ________________"""

        return ContractTemplate(
            name="Partnership Deed",
            category=TemplateCategory.PARTNERSHIP,
            description="Standard partnership deed for small businesses",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Consider registering with Registrar of Firms",
                "Include dispute resolution mechanism",
                "Clarify roles and responsibilities"
            ]
        )
    
    def _create_service_template(self) -> ContractTemplate:
        """Create service contract template"""
        fields = [
            TemplateField("client_name", "Client Name", "text", True),
            TemplateField("provider_name", "Service Provider Name", "text", True),
            TemplateField("service_description", "Service Description", "text", True),
            TemplateField("contract_value", "Contract Value (₹)", "number", True),
            TemplateField("start_date", "Start Date", "date", True),
            TemplateField("end_date", "End Date", "date", True),
            TemplateField("payment_schedule", "Payment Schedule", "choice", True,
                         options=["Monthly", "Milestone-based", "50% advance"]),
        ]
        
        template = """SERVICE AGREEMENT

This Service Agreement ("Agreement") is made on {{effective_date}} between:

**CLIENT:**
{{client_name}}
(Hereinafter referred to as "the Client")

**SERVICE PROVIDER:**
{{provider_name}}
(Hereinafter referred to as "the Service Provider")

**1. SERVICES**
1.1 The Service Provider agrees to provide:
{{service_description}}
1.2 Deliverables: [List specific deliverables]
1.3 Standards: Services shall meet industry standards.

**2. TERM**
2.1 Start Date: {{start_date}}
2.2 End Date: {{end_date}}

**3. COMPENSATION**
3.1 Total Value: ₹{{contract_value}}
3.2 Payment Schedule: {{payment_schedule}}
3.3 Late payment: [X]% interest per month.

**4. RESPONSIBILITIES**
4.1 Client shall:
   - Provide necessary information promptly
   - Make timely payments
   - Cooperate for service delivery

4.2 Service Provider shall:
   - Perform services professionally
   - Meet agreed timelines
   - Maintain confidentiality

**5. INTELLECTUAL PROPERTY**
5.1 Work product shall belong to [Client/Service Provider].
5.2 Pre-existing IP remains with original owner.

**6. TERMINATION**
6.1 Either party may terminate with [X] days notice.
6.2 Immediate termination for material breach.

**7. LIMITATION OF LIABILITY**
7.1 Liability capped at contract value.
7.2 No liability for indirect damages.

**8. CONFIDENTIALITY**
8.1 Both parties maintain confidentiality.
8.2 Survives termination.

**9. GOVERNING LAW**
Governed by laws of India.

Signed:

__________________________
Client

__________________________
Service Provider

Date: ________________"""

        return ContractTemplate(
            name="Service Agreement",
            category=TemplateCategory.SERVICE,
            description="Standard service contract for professional services",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Define deliverables clearly",
                "Include scope limitations",
                "Specify change request process"
            ]
        )
    
    def _create_nda_template(self) -> ContractTemplate:
        """Create NDA template"""
        fields = [
            TemplateField("disclosing_party", "Disclosing Party", "text", True),
            TemplateField("receiving_party", "Receiving Party", "text", True),
            TemplateField("purpose", "Purpose of Disclosure", "text", True),
            TemplateField("confidentiality_period", "Confidentiality Period", "choice", True,
                         options=["2 years", "3 years", "5 years", "Indefinite"]),
        ]
        
        template = """NON-DISCLOSURE AGREEMENT (NDA)

This Non-Disclosure Agreement ("Agreement") is made on {{effective_date}} between:

**DISCLOSING PARTY:**
{{disclosing_party}}
(Hereinafter referred to as "the Disclosing Party")

**RECEIVING PARTY:**
{{receiving_party}}
(Hereinafter referred to as "the Receiving Party")

**RECITALS**
The parties wish to explore a business opportunity regarding:
{{purpose}}

**1. DEFINITION OF CONFIDENTIAL INFORMATION**
1.1 "Confidential Information" includes:
   - Business plans and strategies
   - Financial information
   - Customer lists
   - Technical data and know-how
   - Any information marked as confidential

**2. OBLIGATIONS OF RECEIVING PARTY**
2.1 Keep all Confidential Information secret.
2.2 Use only for the stated purpose.
2.3 Not disclose to third parties without consent.
2.4 Protect with reasonable security measures.

**3. EXCLUSIONS**
3.1 Information publicly available.
3.2 Already known to Receiving Party.
3.3 Independently developed.
3.4 Required by law (with notice to Disclosing Party).

**4. TERM**
4.1 Obligations valid for {{confidentiality_period}}.
4.2 Trade secrets protected indefinitely.

**5. RETURN OF INFORMATION**
5.1 Return or destroy Confidential Information upon request.
5.2 Provide written certification of destruction.

**6. NO LICENSE**
6.1 This Agreement does not grant any license to IP.

**7. GOVERNING LAW**
Governed by laws of India.

**8. REMEDIES**
8.1 Injunctive relief available for breaches.
8.2 Other legal remedies preserved.

Signed:

__________________________
Disclosing Party

__________________________
Receiving Party

Date: ________________"""

        return ContractTemplate(
            name="Non-Disclosure Agreement",
            category=TemplateCategory.NDA,
            description="Standard mutual NDA for business discussions",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Consider mutual vs. one-way NDA",
                "Define purpose clearly",
                "Specify exclusions carefully"
            ]
        )
    
    def _create_consulting_template(self) -> ContractTemplate:
        """Create consulting agreement template"""
        fields = [
            TemplateField("client_name", "Client Name", "text", True),
            TemplateField("consultant_name", "Consultant Name", "text", True),
            TemplateField("project_scope", "Project Scope", "text", True),
            TemplateField("project_fee", "Project Fee (₹)", "number", True),
            TemplateField("start_date", "Start Date", "date", True),
            TemplateField("deliverables", "Key Deliverables", "text", True),
        ]
        
        template = """CONSULTING AGREEMENT

This Consulting Agreement ("Agreement") is made on {{effective_date}} between:

**CLIENT:**
{{client_name}}
(Hereinafter referred to as "the Client")

**CONSULTANT:**
{{consultant_name}}
(Hereinafter referred to as "the Consultant")

**1. ENGAGEMENT**
1.1 The Client engages the Consultant to provide consulting services.
1.2 Project: {{project_scope}}

**2. DELIVERABLES**
{{deliverables}}

**3. TERM**
3.1 Start Date: {{start_date}}
3.2 Duration: [X] months/weeks

**4. COMPENSATION**
4.1 Total Fee: ₹{{project_fee}}
4.2 Payment Schedule:
   - [X]% on signing
   - [Y]% on milestone completion
   - [Z]% on final delivery
4.3 Expenses: [Reimbursable/Not reimbursable]

**5. RELATIONSHIP**
5.1 Independent contractor relationship.
5.2 Consultant responsible for own taxes.
5.3 No employee benefits applicable.

**6. CONFIDENTIALITY**
6.1 Consultant maintains confidentiality.
6.2 IP created belongs to [Client/Consultant].

**7. TERMINATION**
7.1 Either party may terminate with [X] days notice.
7.2 Payment for work completed.

**8. LIABILITY**
8.1 Liability limited to fee paid.
8.2 No consequential damages.

**9. GOVERNING LAW**
Governed by laws of India.

Signed:

__________________________
Client

__________________________
Consultant

Date: ________________"""

        return ContractTemplate(
            name="Consulting Agreement",
            category=TemplateCategory.CONSULTING,
            description="Standard consulting agreement for professional advisors",
            fields=fields,
            template_text=template,
            is_biased=False,
            notes=[
                "Clarify independent contractor status",
                "Define ownership of work product",
                "Include expense reimbursement terms"
            ]
        )
    
    def get_template(self, template_name: str) -> Optional[ContractTemplate]:
        """Get a specific template by name"""
        key = template_name.lower().replace(" ", "_")
        return self.templates.get(key)
    
    def get_templates_by_category(self, category: TemplateCategory) -> List[ContractTemplate]:
        """Get all templates in a category"""
        return [t for t in self.templates.values() if t.category == category]
    
    def get_all_templates(self) -> List[ContractTemplate]:
        """Get all available templates"""
        return list(self.templates.values())
    
    def fill_template(self, template_name: str, field_values: Dict[str, Any]) -> str:
        """Fill a template with provided values"""
        template = self.get_template(template_name)
        if not template:
            raise ValueError(f"Template not found: {template_name}")
        
        filled_text = template.template_text
        for field_name, value in field_values.items():
            placeholder = f"{{{{{field_name}}}}}"
            filled_text = filled_text.replace(placeholder, str(value))
        
        # Add effective date
        from datetime import date
        filled_text = filled_text.replace(
            "{{effective_date}}", 
            date.today().strftime("%d/%m/%Y")
        )
        
        return filled_text
    
    def generate_template_questions(self, template_name: str) -> List[TemplateField]:
        """Get questions to fill a template"""
        template = self.get_template(template_name)
        if not template:
            return []
        return template.fields


def create_template_generator() -> TemplateGenerator:
    """Factory function to create template generator"""
    return TemplateGenerator()
