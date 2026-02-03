"""
LLM-based Contract Analysis Module
Uses Claude or GPT-4 for advanced legal reasoning and explanations
"""
import os
import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


@dataclass
class LLMResponse:
    """Represents a response from the LLM"""
    content: str
    model: str
    tokens_used: int
    success: bool
    error_message: Optional[str] = None


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = None, 
                 max_tokens: int = 4096) -> LLMResponse:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude provider"""
    
    def __init__(self, api_key: str = None, model: str = "claude-3-sonnet-20240229"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.model = model
        self.client = None
        
        if self.api_key and ANTHROPIC_AVAILABLE:
            self.client = anthropic.Anthropic(api_key=self.api_key)
    
    def is_available(self) -> bool:
        return self.client is not None and bool(self.api_key)
    
    def generate(self, prompt: str, system_prompt: str = None,
                 max_tokens: int = 4096) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(
                content="",
                model=self.model,
                tokens_used=0,
                success=False,
                error_message="Anthropic API not available or API key not set"
            )
        
        try:
            messages = [{"role": "user", "content": prompt}]
            
            kwargs = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": messages
            }
            
            if system_prompt:
                kwargs["system"] = system_prompt
            
            response = self.client.messages.create(**kwargs)
            
            return LLMResponse(
                content=response.content[0].text,
                model=self.model,
                tokens_used=response.usage.input_tokens + response.usage.output_tokens,
                success=True
            )
        except Exception as e:
            return LLMResponse(
                content="",
                model=self.model,
                tokens_used=0,
                success=False,
                error_message=str(e)
            )


class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT provider"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.model = model
        self.client = None
        
        if self.api_key and OPENAI_AVAILABLE:
            self.client = openai.OpenAI(api_key=self.api_key)
    
    def is_available(self) -> bool:
        return self.client is not None and bool(self.api_key)
    
    def generate(self, prompt: str, system_prompt: str = None,
                 max_tokens: int = 4096) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(
                content="",
                model=self.model,
                tokens_used=0,
                success=False,
                error_message="OpenAI API not available or API key not set"
            )
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens
            )
            
            return LLMResponse(
                content=response.choices[0].message.content,
                model=self.model,
                tokens_used=response.usage.total_tokens,
                success=True
            )
        except Exception as e:
            return LLMResponse(
                content="",
                model=self.model,
                tokens_used=0,
                success=False,
                error_message=str(e)
            )


class MockLLMProvider(BaseLLMProvider):
    """Mock LLM provider for testing without API keys"""
    
    def __init__(self):
        self.model = "mock-llm"
    
    def is_available(self) -> bool:
        return True
    
    def generate(self, prompt: str, system_prompt: str = None,
                 max_tokens: int = 4096) -> LLMResponse:
        # Generate mock responses based on prompt content
        if "summary" in prompt.lower():
            content = self._generate_mock_summary()
        elif "explain" in prompt.lower():
            content = self._generate_mock_explanation()
        elif "risk" in prompt.lower():
            content = self._generate_mock_risk_analysis()
        elif "alternative" in prompt.lower():
            content = self._generate_mock_alternative()
        else:
            content = "This is a mock response. Configure API keys for actual LLM analysis."
        
        return LLMResponse(
            content=content,
            model=self.model,
            tokens_used=len(content.split()),
            success=True
        )
    
    def _generate_mock_summary(self) -> str:
        return """**Contract Summary**

This contract establishes a business relationship between the parties with the following key terms:

1. **Purpose**: Defines the scope of services/goods to be provided
2. **Duration**: Specifies the term of the agreement
3. **Payment**: Outlines compensation and payment terms
4. **Termination**: Describes conditions for ending the agreement
5. **Confidentiality**: Protects sensitive business information

**Key Points for SME Owners:**
- Review payment terms carefully
- Note any automatic renewal clauses
- Understand termination conditions
- Check liability limitations"""
    
    def _generate_mock_explanation(self) -> str:
        return """**Plain Language Explanation**

This clause means that:

In simple terms, this section of the contract requires you to:
1. Keep certain information private
2. Not share business details with competitors
3. Return all documents when the contract ends

**What this means for your business:**
- You cannot discuss contract details publicly
- Violation could result in legal action
- The obligation continues even after the contract ends

**Recommendation:** This is a standard clause, but ensure the scope is reasonable."""
    
    def _generate_mock_risk_analysis(self) -> str:
        return """**Risk Analysis**

**Risk Level: MEDIUM**

**Identified Concerns:**
1. Broad indemnification language
2. Limited termination rights
3. Automatic renewal clause

**Potential Impact:**
- Financial exposure if disputes arise
- Difficulty exiting the contract
- Unexpected contract extensions

**Mitigation Strategies:**
1. Negotiate liability caps
2. Add mutual termination rights
3. Request removal of auto-renewal"""
    
    def _generate_mock_alternative(self) -> str:
        return """**Suggested Alternative Clause**

Instead of the current language, consider:

"Either party may terminate this Agreement with thirty (30) days prior written notice. In the event of material breach, the non-breaching party may terminate immediately upon written notice, provided the breaching party has been given fifteen (15) days to cure such breach."

**Benefits of this alternative:**
- Provides balanced termination rights
- Includes cure period for breaches
- Clear notice requirements
- Protects both parties equally"""


class ContractAnalyzer:
    """Main class for LLM-based contract analysis"""
    
    SYSTEM_PROMPT = """You are an expert legal assistant specializing in contract analysis for Indian SMEs (Small and Medium Enterprises). Your role is to:

1. Analyze contracts in plain, business-friendly language
2. Identify potential risks and unfavorable terms
3. Explain legal jargon in simple terms
4. Suggest improvements and alternatives
5. Consider Indian legal context and compliance requirements

Always be:
- Clear and concise
- Practical and actionable
- Focused on business impact
- Aware of Indian legal framework

Format your responses with clear headings and bullet points for easy reading."""

    def __init__(self, provider: str = "anthropic"):
        self.provider = self._initialize_provider(provider)
    
    def _initialize_provider(self, provider: str) -> BaseLLMProvider:
        """Initialize the appropriate LLM provider"""
        if provider == "anthropic":
            p = AnthropicProvider()
            if p.is_available():
                return p
        elif provider == "openai":
            p = OpenAIProvider()
            if p.is_available():
                return p
        
        # Fall back to mock provider
        return MockLLMProvider()
    
    def is_llm_available(self) -> bool:
        """Check if a real LLM is available"""
        return not isinstance(self.provider, MockLLMProvider)
    
    def generate_summary(self, contract_text: str, contract_type: str = "Unknown") -> str:
        """Generate a plain-language summary of the contract"""
        prompt = f"""Please provide a comprehensive summary of this {contract_type} contract in plain business language.

CONTRACT TEXT:
{contract_text[:8000]}

Please include:
1. **Overview**: What is this contract about?
2. **Key Parties**: Who are the main parties involved?
3. **Main Obligations**: What are the key responsibilities?
4. **Important Dates**: Any critical timelines or deadlines?
5. **Financial Terms**: Payment amounts, schedules, penalties
6. **Key Risks**: What should the business owner be aware of?
7. **Recommendations**: Any immediate actions needed?

Keep the language simple and suitable for a business owner without legal background."""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error generating summary: {response.error_message}"
    
    def explain_clause(self, clause_text: str, clause_type: str = "general") -> str:
        """Explain a specific clause in plain language"""
        prompt = f"""Please explain this contract clause in simple, plain language that a small business owner can understand.

CLAUSE TYPE: {clause_type}
CLAUSE TEXT:
{clause_text}

Please provide:
1. **What it means**: Simple explanation of the clause
2. **Your obligations**: What you must do
3. **Their obligations**: What the other party must do
4. **Potential risks**: Any concerns to be aware of
5. **Business impact**: How this affects your business
6. **Recommendation**: Is this clause favorable, neutral, or unfavorable?

Use everyday language and avoid legal jargon."""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error explaining clause: {response.error_message}"
    
    def analyze_risks(self, contract_text: str, identified_risks: List[Dict] = None) -> str:
        """Provide detailed risk analysis"""
        risks_context = ""
        if identified_risks:
            risks_context = "\n\nPREVIOUSLY IDENTIFIED RISKS:\n"
            for risk in identified_risks[:10]:
                risks_context += f"- {risk.get('title', 'Unknown')}: {risk.get('description', '')}\n"
        
        prompt = f"""Please provide a detailed risk analysis of this contract from an Indian SME perspective.

CONTRACT TEXT:
{contract_text[:8000]}
{risks_context}

Please analyze:
1. **Overall Risk Level**: Low/Medium/High/Critical
2. **Financial Risks**: Potential monetary exposure
3. **Operational Risks**: Impact on business operations
4. **Legal Risks**: Compliance and enforceability concerns
5. **Strategic Risks**: Long-term business implications

For each risk identified:
- Explain the risk in simple terms
- Assess the likelihood and impact
- Suggest mitigation strategies
- Recommend negotiation points

Consider Indian legal context including:
- Indian Contract Act, 1872
- Arbitration and Conciliation Act, 1996
- Relevant industry regulations"""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error analyzing risks: {response.error_message}"
    
    def suggest_alternatives(self, clause_text: str, risk_type: str = "general") -> str:
        """Suggest alternative clause language"""
        prompt = f"""Please suggest alternative, more balanced language for this contract clause.

ORIGINAL CLAUSE:
{clause_text}

IDENTIFIED ISSUE: {risk_type}

Please provide:
1. **Problem with current clause**: Why is it unfavorable?
2. **Suggested alternative**: Rewritten clause that is more balanced
3. **Key changes**: What was modified and why
4. **Negotiation tips**: How to present this to the other party
5. **Fallback position**: Minimum acceptable changes

The alternative should:
- Be legally sound under Indian law
- Protect the interests of both parties
- Be reasonable and likely to be accepted
- Use clear, unambiguous language"""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error suggesting alternatives: {response.error_message}"
    
    def check_compliance(self, contract_text: str, contract_type: str = "Unknown") -> str:
        """Check compliance with Indian laws"""
        prompt = f"""Please review this {contract_type} contract for compliance with Indian laws and regulations.

CONTRACT TEXT:
{contract_text[:8000]}

Please check compliance with:
1. **Indian Contract Act, 1872**: Valid contract requirements
2. **Indian Stamp Act, 1899**: Stamp duty requirements
3. **Registration Act, 1908**: Registration requirements
4. **Arbitration and Conciliation Act, 1996**: Dispute resolution validity
5. **Information Technology Act, 2000**: Electronic signature validity
6. **Specific Industry Regulations**: Any sector-specific requirements

For each compliance area:
- Is the contract compliant? (Yes/No/Partially)
- What are the specific requirements?
- What actions are needed for compliance?
- What are the consequences of non-compliance?

Provide practical recommendations for ensuring full compliance."""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error checking compliance: {response.error_message}"
    
    def translate_to_simple_english(self, legal_text: str) -> str:
        """Translate legal language to simple English"""
        prompt = f"""Please translate this legal text into simple, everyday English that anyone can understand.

LEGAL TEXT:
{legal_text}

Requirements:
1. Use simple words (avoid legal jargon)
2. Use short sentences
3. Explain any terms that must be kept
4. Maintain the legal meaning
5. Make it readable for someone without legal background

Format: Provide the simplified version followed by a brief note on any important legal implications."""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error translating: {response.error_message}"
    
    def generate_negotiation_points(self, risks: List[Dict], contract_type: str = "Unknown") -> str:
        """Generate negotiation points based on identified risks"""
        risks_text = "\n".join([
            f"- {r.get('title', 'Unknown')}: {r.get('description', '')}"
            for r in risks[:10]
        ])
        
        prompt = f"""Based on the following risks identified in a {contract_type} contract, please provide negotiation strategies.

IDENTIFIED RISKS:
{risks_text}

Please provide for each risk:
1. **Priority**: How important is it to negotiate this? (High/Medium/Low)
2. **Opening position**: What to ask for initially
3. **Fallback position**: Minimum acceptable outcome
4. **Talking points**: How to present your concerns
5. **Trade-offs**: What you might offer in exchange

Also provide:
- Overall negotiation strategy
- Order of issues to address
- Tips for maintaining good business relationship
- When to walk away"""

        response = self.provider.generate(prompt, self.SYSTEM_PROMPT)
        return response.content if response.success else f"Error generating negotiation points: {response.error_message}"


def create_analyzer(provider: str = "anthropic") -> ContractAnalyzer:
    """Factory function to create contract analyzer"""
    return ContractAnalyzer(provider)
