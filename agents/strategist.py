"""
Strategist Agent (Planner Node)
Receives user query and creates a strategic research plan
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from typing import Dict, List
import json
from config import Config


class StrategistAgent:
    """
    The Strategist breaks down the user's market research query 
    into a structured, actionable 4-step execution plan.
    """
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            temperature=0.1,  # Low temperature for structured planning
            google_api_key=Config.GOOGLE_API_KEY
        )
        
        self.planning_prompt = PromptTemplate(
            template="""You are a Strategic Market Research Planner. Your job is to break down competitive analysis requests into actionable steps.

User's Industry/Product Query: {industry_query}

Create a precise 4-step research plan. Each step should be specific and measurable.
First determine the request's scope. If it names specific products/models and asks for a comparison, research only those named products; do not broaden the task to unrelated companies or market leaders. For specifications, prioritize official manufacturer pages and search exact product names alongside the requested attributes. If it asks for a broad market analysis, research relevant competitors in that market.
    "action": "Research products or competitors relevant to the user's query",

REQUIRED OUTPUT FORMAT (JSON):
{{
  "industry": "extracted industry name",
  "research_focus": "specific aspect to analyze",
  "steps": [
    {{
      "step_number": 1,
      "action": "Identify top 5-7 competitors",
      "search_queries": ["list of 2-3 search queries"],
      "data_targets": ["pricing", "features", "market share"]
    }},
    {{
      "step_number": 2,
      "action": "Scrape competitor websites for pricing",
      "search_queries": ["specific searches"],
      "data_targets": ["pricing tables", "product specifications"]
    }},
    {{
      "step_number": 3,
      "action": "Analyze customer reviews and pain points",
      "search_queries": ["review searches"],
      "data_targets": ["customer complaints", "feature requests"]
    }},
    {{
      "step_number": 4,
      "action": "Identify market trends and opportunities",
      "search_queries": ["trend searches"],
      "data_targets": ["emerging technologies", "market gaps"]
    }}
  ],
  "expected_deliverables": [
    "SWOT Analysis",
    "Competitor Comparison Matrix",
    "Market Opportunity Report"
  ]
}}

IMPORTANT: 
- Make queries specific and preserve exact product/model names from the user's query
- For named-product comparisons, search for official specifications and the requested comparison points
- Prefer official manufacturer sources for product facts and reputable sources for market data
- Do not add products or competitors the user did not ask about
- Include a year only when the user asks for current/recent data
- Focus on quantifiable data (pricing, features, market share)
- Identify market gaps only when requested

Generate the research plan now:""",
            input_variables=["industry_query"]
        )
    
    def create_plan(self, industry_query: str) -> Dict:
        """
        Generate a strategic research plan based on the user's query
        
        Args:
            industry_query: The user's competitive analysis request
            
        Returns:
            Dict containing the structured research plan
        """
        try:
            # Generate plan using LLM
            chain = self.planning_prompt | self.llm
            response = chain.invoke({"industry_query": industry_query})
            
            # Parse JSON response
            plan_text = response.content
            
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in plan_text:
                plan_text = plan_text.split("```json")[1].split("```")[0]
            elif "```" in plan_text:
                plan_text = plan_text.split("```")[1].split("```")[0]
            
            plan = json.loads(plan_text.strip())
            
            # Add metadata
            plan["status"] = "planned"
            plan["total_steps"] = len(plan.get("steps", []))
            
            return plan
            
        except json.JSONDecodeError as e:
            # Fallback: create a basic plan structure
            return self._create_fallback_plan(industry_query)
        except Exception as e:
            raise Exception(f"Strategist planning failed: {str(e)}")
    
    def _create_fallback_plan(self, industry_query: str) -> Dict:
        """Create a basic plan if JSON parsing fails"""
        return {
            "industry": industry_query,
            "research_focus": "competitive analysis",
            "steps": [
                {
                    "step_number": 1,
                    "action": "Identify main competitors",
                    "search_queries": [f"{industry_query} top companies 2025"],
                    "data_targets": ["company names", "market position"]
                },
                {
                    "step_number": 2,
                    "action": "Gather pricing information",
                    "search_queries": [f"{industry_query} pricing comparison"],
                    "data_targets": ["pricing", "plans"]
                },
                {
                    "step_number": 3,
                    "action": "Analyze features and offerings",
                    "search_queries": [f"{industry_query} features comparison"],
                    "data_targets": ["features", "capabilities"]
                },
                {
                    "step_number": 4,
                    "action": "Identify market opportunities",
                    "search_queries": [f"{industry_query} trends 2025"],
                    "data_targets": ["trends", "gaps"]
                }
            ],
            "expected_deliverables": ["SWOT Analysis", "Competitor Matrix"],
            "status": "planned",
            "total_steps": 4
        }
    
    def validate_plan(self, plan: Dict) -> bool:
        """Validate that the plan has all required components"""
        required_keys = ["industry", "steps", "expected_deliverables"]
        return all(key in plan for key in required_keys)
