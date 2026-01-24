"""
Consultant Agent (Reporter Node)
Generates final SWOT analysis and competitor reports
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from typing import Dict, List, Optional
from config import Config
import json


class ConsultantAgent:
    """
    The Consultant synthesizes all gathered data into a professional
    business intelligence report with SWOT analysis and recommendations.
    """
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            temperature=Config.TEMPERATURE,
            google_api_key=Config.GOOGLE_API_KEY,
            max_output_tokens=Config.MAX_TOKENS
        )
        
        self.report_prompt = PromptTemplate(
            template="""You are a Senior Market Intelligence Consultant. Generate a comprehensive competitive analysis report.

RESEARCH DATA:
{research_data}

COMPETITOR INFORMATION:
{competitor_info}

USER'S ORIGINAL QUERY: {original_query}

Generate a professional market intelligence report with the following sections:

1. EXECUTIVE SUMMARY (3-4 sentences)
   - Market overview
   - Key findings

2. COMPETITOR LANDSCAPE
   Create a detailed comparison table:
   
   | Competitor | Pricing | Key Features | Market Position | Strengths | Weaknesses |
   |------------|---------|--------------|-----------------|-----------|------------|
   
   Include 5-7 competitors with specific data points.

3. SWOT ANALYSIS
   Analyze the overall market from the perspective of a new entrant:
   
   **STRENGTHS** (of established players):
   - List 4-5 key strengths with evidence
   
   **WEAKNESSES** (gaps in current offerings):
   - List 4-5 weaknesses you've identified
   
   **OPPORTUNITIES** (for new products):
   - List 4-5 market opportunities with specific examples
   
   **THREATS** (market challenges):
   - List 4-5 threats or barriers to entry

4. PRICING INTELLIGENCE
   - Price range analysis
   - Common pricing models
   - Value propositions

5. MARKET GAPS & RECOMMENDATIONS
   - Underserved customer segments
   - Missing features/capabilities
   - Strategic recommendations for a new entrant

6. SOURCES & CITATIONS
   List all URLs referenced with brief descriptions

FORMATTING REQUIREMENTS:
- Use Markdown formatting
- Include specific numbers and data points (not vague statements)
- Cite sources inline using [Source Name](URL)
- Use tables where appropriate
- Be concise but thorough

Generate the report now:""",
            input_variables=["research_data", "competitor_info", "original_query"]
        )
        
        self.qa_prompt = PromptTemplate(
            template="""You are answering follow-up questions about a competitive analysis.

RESEARCH CONTEXT:
{context}

PREVIOUS ANALYSIS:
{previous_report}

USER QUESTION: {question}

Provide a detailed answer based ONLY on the research data provided. If the data doesn't contain the answer, say so clearly.

Include citations to specific sources when possible.

Answer:""",
            input_variables=["context", "previous_report", "question"]
        )
    
    def generate_report(
        self, 
        research_data: str, 
        competitor_info: Dict, 
        original_query: str
    ) -> Dict:
        """
        Generate the final competitive analysis report
        
        Args:
            research_data: Aggregated research findings
            competitor_info: Structured competitor data
            original_query: User's original question
            
        Returns:
            Dictionary containing the report and metadata
        """
        try:
            # Format competitor info
            competitor_text = self._format_competitor_data(competitor_info)
            
            # Generate report
            chain = self.report_prompt | self.llm
            response = chain.invoke({
                "research_data": research_data,
                "competitor_info": competitor_text,
                "original_query": original_query
            })
            
            report = {
                "content": response.content,
                "format": "markdown",
                "sections": self._extract_sections(response.content),
                "word_count": len(response.content.split()),
                "status": "completed"
            }
            
            return report
            
        except Exception as e:
            raise Exception(f"Report generation failed: {str(e)}")
    
    def answer_question(
        self, 
        question: str, 
        context: str, 
        previous_report: str
    ) -> str:
        """
        Answer follow-up questions based on the research
        
        Args:
            question: User's follow-up question
            context: Relevant context from vector store
            previous_report: The main report generated earlier
            
        Returns:
            Answer string
        """
        try:
            chain = self.qa_prompt | self.llm
            response = chain.invoke({
                "question": question,
                "context": context,
                "previous_report": previous_report
            })
            
            return response.content
            
        except Exception as e:
            return f"Error answering question: {str(e)}"
    
    def _format_competitor_data(self, competitor_info: Dict) -> str:
        """Format competitor information into readable text"""
        if not competitor_info:
            return "No specific competitor data available."
        
        formatted = []
        
        for competitor, data in competitor_info.items():
            formatted.append(f"\n## {competitor}")
            
            if "pricing" in data:
                formatted.append(f"Pricing: {data['pricing']}")
            
            if "features" in data:
                formatted.append(f"Features: {', '.join(data['features'][:5])}")
            
            if "sources" in data:
                formatted.append(f"Sources: {', '.join(data['sources'][:3])}")
        
        return "\n".join(formatted)
    
    def _extract_sections(self, report_content: str) -> Dict[str, str]:
        """Extract different sections from the report"""
        sections = {}
        
        # Try to split by markdown headers
        lines = report_content.split('\n')
        current_section = "introduction"
        current_content = []
        
        for line in lines:
            if line.startswith('##') or line.startswith('# '):
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                
                # Start new section
                current_section = line.strip('#').strip().lower().replace(' ', '_')
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def generate_swot_summary(self, full_report: str) -> Dict:
        """
        Extract just the SWOT analysis from the full report
        
        Args:
            full_report: The complete report content
            
        Returns:
            Dictionary with SWOT components
        """
        # Simple extraction based on markdown headers
        swot = {
            "strengths": [],
            "weaknesses": [],
            "opportunities": [],
            "threats": []
        }
        
        lines = full_report.split('\n')
        current_category = None
        
        for line in lines:
            line_lower = line.lower()
            
            if 'strength' in line_lower and line.startswith(('**', '#', '-')):
                current_category = 'strengths'
            elif 'weakness' in line_lower and line.startswith(('**', '#', '-')):
                current_category = 'weaknesses'
            elif 'opportunit' in line_lower and line.startswith(('**', '#', '-')):
                current_category = 'opportunities'
            elif 'threat' in line_lower and line.startswith(('**', '#', '-')):
                current_category = 'threats'
            elif line.strip().startswith('-') and current_category:
                # This is a bullet point under a SWOT category
                swot[current_category].append(line.strip('- ').strip())
        
        return swot
    
    def create_competitor_matrix(self, competitors: List[Dict]) -> str:
        """
        Create a comparison matrix from competitor data
        
        Args:
            competitors: List of competitor dictionaries
            
        Returns:
            Markdown table string
        """
        if not competitors:
            return "No competitor data available for matrix."
        
        # Build table header
        table = "| Competitor | Pricing | Key Features | Strengths | Weaknesses |\n"
        table += "|------------|---------|--------------|-----------|------------|\n"
        
        # Add rows
        for comp in competitors[:7]:  # Limit to 7
            name = comp.get("name", "Unknown")
            pricing = comp.get("pricing", "N/A")
            features = ", ".join(comp.get("features", [])[:3])
            strengths = comp.get("strengths", "N/A")
            weaknesses = comp.get("weaknesses", "N/A")
            
            table += f"| {name} | {pricing} | {features} | {strengths} | {weaknesses} |\n"
        
        return table
