"""
Deep Research Agent using LangGraph's create_react_agent for AI readiness assessment
"""

from typing import Dict, Any, List, Optional
from tavily import TavilyClient
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from app.models.maturity_framework import (
    MATURITY_FRAMEWORK,
    Dimension,
    MaturityLevel,
    get_maturity_level,
    INDUSTRY_TEMPLATES
)


class BrandResearchAgent:
    """Agent specialized in researching brands and assessing AI maturity using LangGraph"""

    def __init__(self, anthropic_api_key: str, tavily_api_key: str):
        self.anthropic_api_key = anthropic_api_key
        self.tavily_api_key = tavily_api_key
        self.tavily_client = TavilyClient(api_key=tavily_api_key)

        # Initialize the model
        self.model = ChatAnthropic(
            model="claude-opus-4-5-20251101",
            api_key=anthropic_api_key,
            temperature=0.3
        )

        # Create tools
        self.tools = self._create_tools()

        # Create the ReAct agent using LangGraph
        self.agent = self._create_agent()

    def _create_tools(self) -> List:
        """Create tools for the research agent"""

        tavily_client = self.tavily_client

        @tool
        def search_company_ai_initiatives(company_name: str) -> str:
            """Search for a company's AI and machine learning initiatives, projects, and announcements."""
            try:
                results = tavily_client.search(
                    query=f"{company_name} AI artificial intelligence machine learning initiatives projects announcements",
                    max_results=5,
                    search_depth="advanced"
                )

                formatted = []
                for r in results.get('results', []):
                    formatted.append(f"**{r.get('title', 'N/A')}**\n{r.get('content', 'N/A')}\n")

                return "\n---\n".join(formatted) if formatted else "No AI initiatives found"
            except Exception as e:
                return f"Search error: {str(e)}"

        @tool
        def search_company_tech_stack(company_name: str) -> str:
            """Search for a company's technology stack, data infrastructure, and cloud platforms."""
            try:
                results = tavily_client.search(
                    query=f"{company_name} technology stack data infrastructure cloud platform engineering",
                    max_results=5,
                    search_depth="advanced"
                )

                formatted = []
                for r in results.get('results', []):
                    formatted.append(f"**{r.get('title', 'N/A')}**\n{r.get('content', 'N/A')}\n")

                return "\n---\n".join(formatted) if formatted else "No tech stack info found"
            except Exception as e:
                return f"Search error: {str(e)}"

        @tool
        def search_company_ai_strategy(company_name: str) -> str:
            """Search for a company's AI strategy, vision, and leadership statements about AI."""
            try:
                results = tavily_client.search(
                    query=f"{company_name} AI strategy vision CEO leadership artificial intelligence future",
                    max_results=5,
                    search_depth="advanced"
                )

                formatted = []
                for r in results.get('results', []):
                    formatted.append(f"**{r.get('title', 'N/A')}**\n{r.get('content', 'N/A')}\n")

                return "\n---\n".join(formatted) if formatted else "No AI strategy info found"
            except Exception as e:
                return f"Search error: {str(e)}"

        @tool
        def search_company_ai_talent(company_name: str) -> str:
            """Search for a company's AI talent, hiring, and team information."""
            try:
                results = tavily_client.search(
                    query=f"{company_name} AI team data science machine learning engineers hiring jobs",
                    max_results=5,
                    search_depth="advanced"
                )

                formatted = []
                for r in results.get('results', []):
                    formatted.append(f"**{r.get('title', 'N/A')}**\n{r.get('content', 'N/A')}\n")

                return "\n---\n".join(formatted) if formatted else "No talent info found"
            except Exception as e:
                return f"Search error: {str(e)}"

        @tool
        def search_company_ai_ethics(company_name: str) -> str:
            """Search for a company's AI ethics, governance, and responsible AI practices."""
            try:
                results = tavily_client.search(
                    query=f"{company_name} AI ethics responsible AI governance bias fairness",
                    max_results=5,
                    search_depth="advanced"
                )

                formatted = []
                for r in results.get('results', []):
                    formatted.append(f"**{r.get('title', 'N/A')}**\n{r.get('content', 'N/A')}\n")

                return "\n---\n".join(formatted) if formatted else "No ethics info found"
            except Exception as e:
                return f"Search error: {str(e)}"

        return [
            search_company_ai_initiatives,
            search_company_tech_stack,
            search_company_ai_strategy,
            search_company_ai_talent,
            search_company_ai_ethics
        ]

    def _create_agent(self):
        """Create a ReAct agent using LangGraph's create_react_agent"""

        system_prompt = """You are an expert AI readiness assessor conducting comprehensive research on companies.

Your goal is to gather evidence about a company's AI maturity across 8 dimensions:
1. Data Infrastructure & Quality
2. AI Strategy & Vision
3. Talent & Skills
4. AI Use Cases & Applications
5. AI Governance & Risk Management
6. AI Ethics & Responsibility
7. ROI Measurement & Value Realization
8. Technology Stack & Infrastructure

RESEARCH METHODOLOGY:
1. Use ALL available search tools to gather comprehensive information
2. Search for AI initiatives, tech stack, strategy, talent, and ethics
3. Look for specific evidence: announcements, products, hiring, partnerships
4. Note gaps where information is limited

OUTPUT FORMAT:
After gathering information, provide a structured analysis for each dimension:
- Evidence found
- Estimated maturity level (Initial/Developing/Defined/Managed/Optimizing)
- Key strengths
- Key gaps
- Consulting opportunities

Be thorough - use multiple tools and search queries to build a complete picture."""

        # Create the ReAct agent with LangGraph
        agent = create_react_agent(
            model=self.model,
            tools=self.tools,
            prompt=system_prompt
        )

        return agent

    async def research_company(
        self,
        company_name: str,
        company_website: Optional[str] = None,
        industry: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Conduct comprehensive research using the LangGraph ReAct agent
        """

        # Build the research request
        research_request = f"""Research the AI readiness of: {company_name}
"""
        if company_website:
            research_request += f"Website: {company_website}\n"
        if industry:
            research_request += f"Industry: {industry}\n"

        research_request += """
Please conduct a thorough investigation:
1. Search for their AI initiatives and projects
2. Research their technology stack and data infrastructure
3. Look for AI strategy and leadership statements
4. Find information about their AI/ML talent and hiring
5. Search for AI ethics and governance practices

After gathering all information, provide a comprehensive assessment across all 8 dimensions of AI maturity."""

        # Run the agent
        config = {"configurable": {"thread_id": f"assessment-{company_name}"}}

        result = self.agent.invoke(
            {"messages": [HumanMessage(content=research_request)]},
            config=config
        )

        # Extract the final response
        messages = result.get("messages", [])
        final_response = messages[-1].content if messages else "No response generated"

        return {
            "company_name": company_name,
            "company_website": company_website,
            "industry": industry,
            "research_findings": final_response,
            "full_conversation": [{"role": "assistant", "content": final_response}],
            "tool_calls_made": len([m for m in messages if hasattr(m, 'tool_calls') and m.tool_calls])
        }

    def generate_assessment_prompt(
        self,
        research_findings: str,
        dimension: Dimension
    ) -> str:
        """Generate a prompt for scoring a specific dimension based on research findings"""

        dimension_def = MATURITY_FRAMEWORK[dimension]

        prompt = f"""Based on the research findings below, assess the company's maturity level for: {dimension_def.name}

Description: {dimension_def.description}

Maturity Levels:
"""

        for level in MaturityLevel:
            criteria = dimension_def.levels[level]
            prompt += f"\n{level.value.upper()} ({criteria.score_range[0]}-{criteria.score_range[1]}): {criteria.description}\n"
            prompt += "Characteristics:\n"
            for char in criteria.characteristics:
                prompt += f"  - {char}\n"

        prompt += f"\nResearch Findings:\n{research_findings}\n\n"
        prompt += f"""Provide your assessment as JSON:
{{
    "dimension": "{dimension.value}",
    "score": <0-100>,
    "maturity_level": "<level>",
    "evidence": ["<evidence1>", "<evidence2>"],
    "strengths": ["<strength1>", "<strength2>"],
    "gaps": ["<gap1>", "<gap2>"],
    "recommendations": ["<rec1>", "<rec2>", "<rec3>"]
}}"""

        return prompt


def create_brand_research_agent(anthropic_api_key: str, tavily_api_key: str) -> BrandResearchAgent:
    """Factory function to create a brand research agent"""
    return BrandResearchAgent(anthropic_api_key, tavily_api_key)
