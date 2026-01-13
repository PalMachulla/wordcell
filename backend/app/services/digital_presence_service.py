"""
Service for managing Digital Presence assessments (SEO/AEO/CRO)
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

from langchain_anthropic import ChatAnthropic

from app.models.digital_presence_framework import (
    DIGITAL_PRESENCE_FRAMEWORK,
    DigitalPresenceDimension,
    MaturityLevel,
    get_digital_presence_maturity_level
)
from app.agents.page_analysis_agent import PageAnalysisAgent
from app.db import database as db


class AssessmentStatus(str, Enum):
    PENDING = "pending"
    RESEARCHING = "researching"  # Analyzing pages
    ANALYZING = "analyzing"       # Scoring dimensions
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
        assessment_type: str,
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
            assessment_type=assessment_type,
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


class DigitalPresenceService:
    """Service for conducting Digital Presence assessments"""

    def __init__(self, anthropic_api_key: str):
        self.anthropic_api_key = anthropic_api_key
        self.analysis_agent = PageAnalysisAgent(anthropic_api_key)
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
        company_website: str,
        industry: Optional[str] = None
    ) -> AssessmentResult:
        """
        Start a new Digital Presence assessment

        Args:
            assessment_id: Unique identifier for this assessment
            company_name: Name of company to assess
            company_website: Company website URL (required for this assessment type)
            industry: Optional industry classification

        Returns:
            Initial assessment result object
        """

        assessment = AssessmentResult(
            assessment_id=assessment_id,
            company_name=company_name,
            company_website=company_website,
            industry=industry,
            assessment_type="digital_presence",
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

    async def analyze_website(self, assessment_id: str, progress_callback=None) -> Dict[str, Any]:
        """
        Analyze the company website using the page analysis agent

        Args:
            assessment_id: ID of the assessment
            progress_callback: Optional callback for progress events

        Returns:
            Analysis findings
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Update status
        assessment["status"] = AssessmentStatus.RESEARCHING
        self._save_assessment(assessment_id, assessment)

        try:
            # Run page analysis agent with progress callback
            analysis_result = await self.analysis_agent.analyze_website(
                company_name=assessment["company_name"],
                website_url=assessment["company_website"],
                industry=assessment["industry"],
                progress_callback=lambda t, m, d=None: progress_callback(assessment_id, t, m, d) if progress_callback else None
            )

            return analysis_result

        except Exception as e:
            assessment["status"] = AssessmentStatus.ERROR
            assessment["error"] = str(e)
            self._save_assessment(assessment_id, assessment)
            raise

    async def analyze_dimension(
        self,
        assessment_id: str,
        dimension: DigitalPresenceDimension,
        analysis_findings: str
    ) -> DimensionScore:
        """
        Analyze a specific dimension and generate a score

        Args:
            assessment_id: ID of the assessment
            dimension: Dimension to analyze
            analysis_findings: Analysis findings to base scoring on

        Returns:
            Dimension score
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Generate scoring prompt
        prompt = self.analysis_agent.generate_dimension_prompt(
            analysis_findings=analysis_findings,
            dimension=dimension
        )

        # Get scoring from model
        response = await self.scoring_model.ainvoke(prompt)

        # Parse response (expecting JSON)
        try:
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

        except json.JSONDecodeError:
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
        analysis_findings: str,
        progress_callback=None
    ) -> AssessmentResult:
        """
        Complete the full assessment by analyzing all dimensions

        Args:
            assessment_id: ID of the assessment
            analysis_findings: Complete analysis findings
            progress_callback: Optional callback for progress events

        Returns:
            Final assessment result
        """

        assessment = self._get_assessment(assessment_id)
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Update status
        assessment["status"] = AssessmentStatus.ANALYZING
        self._save_assessment(assessment_id, assessment)

        # Dimension labels for progress reporting
        dimension_labels = {
            "technical_seo": "Technical SEO",
            "content_quality": "Content Quality",
            "on_page_seo": "On-Page SEO",
            "structured_data": "Structured Data (AEO)",
            "ai_content_readability": "AI Content Readability",
            "faq_optimization": "FAQ Optimization",
            "conversion_elements": "Conversion Elements (CRO)",
            "trust_signals": "Trust Signals"
        }

        try:
            # Analyze each dimension
            dimension_scores = {}

            for dimension in DigitalPresenceDimension:
                if progress_callback:
                    progress_callback(assessment_id, "analysis", f"Scoring: {dimension_labels.get(dimension.value, dimension.value)}")

                score = await self.analyze_dimension(
                    assessment_id=assessment_id,
                    dimension=dimension,
                    analysis_findings=analysis_findings
                )
                dimension_scores[dimension.value] = score

                if progress_callback:
                    progress_callback(assessment_id, "score", f"{dimension_labels.get(dimension.value, dimension.value)}", f"Score: {score['score']}/100")

            # Calculate overall score (weighted average)
            overall_score = 0.0
            for dimension in DigitalPresenceDimension:
                weight = DIGITAL_PRESENCE_FRAMEWORK[dimension].weight
                score = dimension_scores[dimension.value]["score"]
                overall_score += weight * score

            overall_maturity_level = get_digital_presence_maturity_level(overall_score)

            # Aggregate recommendations and consulting opportunities
            all_recommendations = []
            consulting_opportunities = []

            for dim_name, dim_score in dimension_scores.items():
                for rec in dim_score["recommendations"]:
                    # Determine category
                    category = "SEO"
                    if dim_name in ["structured_data", "ai_content_readability", "faq_optimization"]:
                        category = "AEO"
                    elif dim_name in ["conversion_elements", "trust_signals"]:
                        category = "CRO"

                    consulting_opportunities.append({
                        "dimension": dim_name,
                        "category": category,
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
                f"[{opp['category']}] {opp['dimension'].upper()}: {opp['opportunity']}"
                for opp in sorted_opportunities[:12]
            ]

            # Generate summary
            research_summary = await self._generate_summary(
                company_name=assessment["company_name"],
                website_url=assessment["company_website"],
                analysis_findings=analysis_findings,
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
        website_url: str,
        analysis_findings: str,
        dimension_scores: Dict[str, DimensionScore],
        overall_score: float
    ) -> str:
        """Generate an executive summary of the digital presence assessment"""

        # Calculate category averages
        seo_dims = ["technical_seo", "content_quality", "on_page_seo"]
        aeo_dims = ["structured_data", "ai_content_readability", "faq_optimization"]
        cro_dims = ["conversion_elements", "trust_signals"]

        seo_avg = sum(dimension_scores[d]["score"] for d in seo_dims) / len(seo_dims)
        aeo_avg = sum(dimension_scores[d]["score"] for d in aeo_dims) / len(aeo_dims)
        cro_avg = sum(dimension_scores[d]["score"] for d in cro_dims) / len(cro_dims)

        prompt = f"""Based on the Digital Presence assessment for {company_name} ({website_url}), generate a concise executive summary.

Overall Score: {overall_score:.1f}/100

Category Scores:
- SEO (Technical, Content, On-Page): {seo_avg:.1f}/100
- AEO (Structured Data, AI Readability, FAQ): {aeo_avg:.1f}/100
- CRO (Conversion Elements, Trust Signals): {cro_avg:.1f}/100

Dimension Scores:
{json.dumps({k: v['score'] for k, v in dimension_scores.items()}, indent=2)}

Analysis Summary:
{analysis_findings[:2000]}

Generate a 3-4 paragraph executive summary that:
1. Summarizes the website's current digital presence maturity
2. Highlights key SEO/AEO/CRO strengths
3. Identifies critical gaps, especially for AI discoverability (AEO)
4. Provides strategic recommendations for improvement

Keep it professional, data-driven, and actionable. Focus especially on AEO (Answer Engine Optimization) since this is critical for AI-era visibility."""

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
        """List all digital presence assessments from database"""
        all_assessments = db.list_assessments()
        return [a for a in all_assessments if a.get("assessment_type") == "digital_presence"]
