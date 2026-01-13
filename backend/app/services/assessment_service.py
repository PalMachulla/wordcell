"""
Service for managing AI readiness assessments
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

from langchain_anthropic import ChatAnthropic

from app.models.maturity_framework import (
    MATURITY_FRAMEWORK,
    Dimension,
    MaturityLevel,
    get_maturity_level,
    INDUSTRY_TEMPLATES
)
from app.agents.brand_research_agent import BrandResearchAgent
from app.db import database as db


class AssessmentStatus(str, Enum):
    PENDING = "pending"
    RESEARCHING = "researching"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    ERROR = "error"


class DimensionScore(dict):
    """Score for a single dimension"""

    def __init__(
        self,
        dimension: str,
        score: float,
        maturity_level: str,
        evidence: List[str],
        strengths: List[str],
        gaps: List[str],
        recommendations: List[str],
        confidence: str = "medium"
    ):
        super().__init__(
            dimension=dimension,
            score=score,
            maturity_level=maturity_level,
            evidence=evidence,
            strengths=strengths,
            gaps=gaps,
            recommendations=recommendations,
            confidence=confidence
        )


class AssessmentResult(dict):
    """Complete assessment result"""

    def __init__(
        self,
        assessment_id: str,
        company_name: str,
        company_website: Optional[str],
        industry: Optional[str],
        status: AssessmentStatus,
        overall_score: Optional[float],
        overall_maturity_level: Optional[str],
        dimension_scores: Dict[str, DimensionScore],
        research_summary: Optional[str],
        recommendations: List[str],
        consulting_opportunities: List[Dict[str, Any]],
        timestamp: str,
        error: Optional[str] = None
    ):
        super().__init__(
            assessment_id=assessment_id,
            company_name=company_name,
            company_website=company_website,
            industry=industry,
            status=status,
            overall_score=overall_score,
            overall_maturity_level=overall_maturity_level,
            dimension_scores=dimension_scores,
            research_summary=research_summary,
            recommendations=recommendations,
            consulting_opportunities=consulting_opportunities,
            timestamp=timestamp,
            error=error
        )


class AssessmentService:
    """Service for conducting AI readiness assessments"""

    def __init__(self, anthropic_api_key: str, tavily_api_key: str):
        self.anthropic_api_key = anthropic_api_key
        self.tavily_api_key = tavily_api_key
        self.research_agent = BrandResearchAgent(anthropic_api_key, tavily_api_key)
        self.scoring_model = ChatAnthropic(
            model="claude-opus-4-5-20251101",
            api_key=anthropic_api_key,
            temperature=0.1
        )
        # In-memory cache for active assessments (persisted to SQLite)
        self._cache: Dict[str, AssessmentResult] = {}

    async def start_assessment(
        self,
        assessment_id: str,
        company_name: str,
        company_website: Optional[str] = None,
        industry: Optional[str] = None
    ) -> AssessmentResult:
        """
        Start a new AI readiness assessment

        Args:
            assessment_id: Unique identifier for this assessment
            company_name: Name of company to assess
            company_website: Optional company website
            industry: Optional industry classification

        Returns:
            Initial assessment result object
        """

        # Initialize assessment record
        assessment = AssessmentResult(
            assessment_id=assessment_id,
            company_name=company_name,
            company_website=company_website,
            industry=industry,
            status=AssessmentStatus.PENDING,
            overall_score=None,
            overall_maturity_level=None,
            dimension_scores={},
            research_summary=None,
            recommendations=[],
            consulting_opportunities=[],
            timestamp=datetime.utcnow().isoformat()
        )

        self._cache[assessment_id] = assessment
        db.save_assessment(dict(assessment))
        return assessment

    async def conduct_research(self, assessment_id: str) -> Dict[str, Any]:
        """
        Conduct deep research on the company

        Args:
            assessment_id: ID of the assessment

        Returns:
            Research findings
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Update status
        assessment["status"] = AssessmentStatus.RESEARCHING
        self._save_assessment(assessment_id, assessment)

        try:
            # Run deep research agent
            research_result = await self.research_agent.research_company(
                company_name=assessment["company_name"],
                company_website=assessment["company_website"],
                industry=assessment["industry"]
            )

            return research_result

        except Exception as e:
            assessment["status"] = AssessmentStatus.ERROR
            assessment["error"] = str(e)
            self._save_assessment(assessment_id, assessment)
            raise

    async def analyze_dimension(
        self,
        assessment_id: str,
        dimension: Dimension,
        research_findings: str
    ) -> DimensionScore:
        """
        Analyze a specific dimension and generate a score

        Args:
            assessment_id: ID of the assessment
            dimension: Dimension to analyze
            research_findings: Research findings to base analysis on

        Returns:
            Dimension score
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Generate scoring prompt
        prompt = self.research_agent.generate_assessment_prompt(
            research_findings=research_findings,
            dimension=dimension
        )

        # Get scoring from model
        response = await self.scoring_model.ainvoke(prompt)

        # Parse response (expecting JSON)
        try:
            # Extract JSON from response
            content = response.content
            if isinstance(content, list):
                content = content[0].text if content else "{}"

            # Find JSON in response
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            json_str = content[start_idx:end_idx] if start_idx != -1 else content

            result = json.loads(json_str)

            dimension_score = DimensionScore(
                dimension=result.get("dimension", dimension.value),
                score=float(result.get("score", 0)),
                maturity_level=result.get("maturity_level", "initial"),
                evidence=result.get("evidence", []),
                strengths=result.get("strengths", []),
                gaps=result.get("gaps", []),
                recommendations=result.get("recommendations", [])
            )

            return dimension_score

        except json.JSONDecodeError as e:
            # Fallback if JSON parsing fails
            return DimensionScore(
                dimension=dimension.value,
                score=0,
                maturity_level="initial",
                evidence=["Unable to parse assessment results"],
                strengths=[],
                gaps=["Assessment parsing failed"],
                recommendations=["Conduct manual assessment"],
                confidence="low"
            )

    async def complete_assessment(
        self,
        assessment_id: str,
        research_findings: str
    ) -> AssessmentResult:
        """
        Complete the full assessment by analyzing all dimensions

        Args:
            assessment_id: ID of the assessment
            research_findings: Complete research findings

        Returns:
            Final assessment result
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Update status
        assessment["status"] = AssessmentStatus.ANALYZING
        self._save_assessment(assessment_id, assessment)

        try:
            # Analyze each dimension
            dimension_scores = {}

            for dimension in Dimension:
                score = await self.analyze_dimension(
                    assessment_id=assessment_id,
                    dimension=dimension,
                    research_findings=research_findings
                )
                dimension_scores[dimension.value] = score

            # Calculate overall score (weighted average)
            overall_score = 0.0
            for dimension in Dimension:
                weight = MATURITY_FRAMEWORK[dimension].weight
                score = dimension_scores[dimension.value]["score"]
                overall_score += weight * score

            overall_maturity_level = get_maturity_level(overall_score)

            # Aggregate recommendations
            all_recommendations = []
            consulting_opportunities = []

            for dim_name, dim_score in dimension_scores.items():
                for rec in dim_score["recommendations"]:
                    consulting_opportunities.append({
                        "dimension": dim_name,
                        "opportunity": rec,
                        "priority": "high" if dim_score["score"] < 40 else "medium" if dim_score["score"] < 60 else "low"
                    })

            # Prioritize top recommendations
            sorted_opportunities = sorted(
                consulting_opportunities,
                key=lambda x: (
                    0 if x["priority"] == "high" else 1 if x["priority"] == "medium" else 2,
                    dimension_scores[x["dimension"]]["score"]
                )
            )

            all_recommendations = [
                f"{opp['dimension'].upper()}: {opp['opportunity']}"
                for opp in sorted_opportunities[:10]  # Top 10 recommendations
            ]

            # Generate research summary
            research_summary = await self._generate_summary(
                company_name=assessment["company_name"],
                research_findings=research_findings,
                dimension_scores=dimension_scores,
                overall_score=overall_score
            )

            # Update assessment with results
            assessment["status"] = AssessmentStatus.COMPLETED
            assessment["overall_score"] = round(overall_score, 1)
            assessment["overall_maturity_level"] = overall_maturity_level.value
            assessment["dimension_scores"] = dimension_scores
            assessment["research_summary"] = research_summary
            assessment["recommendations"] = all_recommendations
            assessment["consulting_opportunities"] = sorted_opportunities

            self._save_assessment(assessment_id, assessment)

            return assessment

        except Exception as e:
            assessment["status"] = AssessmentStatus.ERROR
            assessment["error"] = str(e)
            self._save_assessment(assessment_id, assessment)
            raise

    async def _generate_summary(
        self,
        company_name: str,
        research_findings: str,
        dimension_scores: Dict[str, DimensionScore],
        overall_score: float
    ) -> str:
        """Generate an executive summary of the assessment"""

        prompt = f"""Based on the AI readiness assessment for {company_name}, generate a concise executive summary.

Overall Score: {overall_score:.1f}/100

Dimension Scores:
{json.dumps({k: v['score'] for k, v in dimension_scores.items()}, indent=2)}

Research Findings:
{research_findings[:2000]}  # Truncate for context

Generate a 3-4 paragraph executive summary that:
1. Summarizes the company's current AI maturity
2. Highlights key strengths
3. Identifies critical gaps
4. Provides strategic recommendations

Keep it professional, data-driven, and actionable."""

        response = await self.scoring_model.ainvoke(prompt)
        return response.content if isinstance(response.content, str) else str(response.content)

    def _get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Get assessment from cache or database"""
        if assessment_id in self._cache:
            return self._cache[assessment_id]
        return db.get_assessment(assessment_id)

    def _save_assessment(self, assessment_id: str, assessment: Dict[str, Any]) -> None:
        """Save assessment to cache and database"""
        self._cache[assessment_id] = assessment
        db.save_assessment(dict(assessment))

    def get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve an assessment by ID"""
        return self._get_assessment(assessment_id)

    def list_assessments(self) -> List[Dict[str, Any]]:
        """List all assessments from database"""
        return db.list_assessments()
