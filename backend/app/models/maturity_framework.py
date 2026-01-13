"""
AI Maturity Assessment Framework
Defines the 8 dimensions and 5-level maturity scale for assessing AI readiness
"""

from enum import Enum
from typing import Dict, List
from pydantic import BaseModel


class MaturityLevel(str, Enum):
    INITIAL = "initial"
    DEVELOPING = "developing"
    DEFINED = "defined"
    MANAGED = "managed"
    OPTIMIZING = "optimizing"


class Dimension(str, Enum):
    DATA = "data"
    STRATEGY = "strategy"
    TALENT = "talent"
    USE_CASES = "use_cases"
    GOVERNANCE = "governance"
    ETHICS = "ethics"
    ROI_MEASUREMENT = "roi_measurement"
    TECH_STACK = "tech_stack"


class LevelCriteria(BaseModel):
    level: MaturityLevel
    score_range: tuple[int, int]  # 0-100 range for this level
    description: str
    characteristics: List[str]
    key_questions: List[str]


class DimensionDefinition(BaseModel):
    name: str
    description: str
    weight: float  # Weight in overall score (should sum to 1.0)
    levels: Dict[MaturityLevel, LevelCriteria]


# Maturity Framework Definition
MATURITY_FRAMEWORK: Dict[Dimension, DimensionDefinition] = {
    Dimension.DATA: DimensionDefinition(
        name="Data Infrastructure & Quality",
        description="Assessment of data collection, storage, quality, and accessibility",
        weight=0.15,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Ad-hoc data management with siloed systems",
                characteristics=[
                    "Data scattered across multiple disconnected systems",
                    "No clear data ownership or governance",
                    "Limited data quality controls",
                    "Manual data processes dominate"
                ],
                key_questions=[
                    "Is data centralized or in silos?",
                    "What data quality issues exist?",
                    "How is data currently stored and accessed?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic data infrastructure with some standardization",
                characteristics=[
                    "Initial data consolidation efforts underway",
                    "Basic data quality checks in place",
                    "Some data documentation exists",
                    "Beginning to track data lineage"
                ],
                key_questions=[
                    "What percentage of data is centralized?",
                    "Are data quality metrics tracked?",
                    "Is there a data catalog?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Standardized data practices with clear policies",
                characteristics=[
                    "Centralized data lake or warehouse exists",
                    "Data quality standards defined and monitored",
                    "Comprehensive data catalog maintained",
                    "Data governance policies documented"
                ],
                key_questions=[
                    "How mature is the data infrastructure?",
                    "Are data standards enforced?",
                    "What data governance is in place?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Proactive data management with analytics capabilities",
                characteristics=[
                    "Real-time data pipelines operational",
                    "Advanced data quality monitoring",
                    "Self-service analytics available",
                    "Data lineage fully tracked"
                ],
                key_questions=[
                    "Are real-time data capabilities available?",
                    "Can teams self-serve data needs?",
                    "How automated are data processes?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Data-driven culture with AI-ready infrastructure",
                characteristics=[
                    "ML-ready feature store implemented",
                    "Automated data quality and drift detection",
                    "Data mesh architecture for scalability",
                    "Advanced metadata management"
                ],
                key_questions=[
                    "Is data infrastructure ML-optimized?",
                    "Are feature stores in use?",
                    "How sophisticated is data automation?"
                ]
            )
        }
    ),

    Dimension.STRATEGY: DimensionDefinition(
        name="AI Strategy & Vision",
        description="Clarity and alignment of AI strategy with business objectives",
        weight=0.15,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No formal AI strategy, opportunistic experimentation",
                characteristics=[
                    "AI efforts are isolated experiments",
                    "No executive buy-in or sponsorship",
                    "Unclear business value or ROI",
                    "No roadmap or long-term vision"
                ],
                key_questions=[
                    "Is there a documented AI strategy?",
                    "Does leadership support AI initiatives?",
                    "What is the AI vision for the company?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Emerging AI awareness with pilot projects",
                characteristics=[
                    "Leadership beginning to understand AI potential",
                    "Initial business cases developed",
                    "Small pilot projects in progress",
                    "Budget allocated for exploration"
                ],
                key_questions=[
                    "Are there active AI pilots?",
                    "What budget is allocated to AI?",
                    "How engaged is leadership?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Documented AI strategy aligned with business goals",
                characteristics=[
                    "Formal AI strategy document exists",
                    "Clear alignment with business objectives",
                    "Multi-year AI roadmap defined",
                    "Dedicated AI budget and resources"
                ],
                key_questions=[
                    "Is the AI strategy documented and communicated?",
                    "How does AI align with business strategy?",
                    "What is on the AI roadmap?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Strategic AI deployment with measured outcomes",
                characteristics=[
                    "AI integrated into business planning",
                    "Regular strategy reviews and updates",
                    "Portfolio approach to AI projects",
                    "Clear success metrics and KPIs"
                ],
                key_questions=[
                    "How is AI strategy performance measured?",
                    "Is AI part of annual business planning?",
                    "What governance exists for AI initiatives?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="AI as a core competitive advantage and differentiator",
                characteristics=[
                    "AI central to business model",
                    "Continuous innovation in AI capabilities",
                    "Industry leadership in AI adoption",
                    "AI drives strategic decisions"
                ],
                key_questions=[
                    "Is AI a core competitive differentiator?",
                    "How does AI drive business innovation?",
                    "What is the company's AI market position?"
                ]
            )
        }
    ),

    Dimension.TALENT: DimensionDefinition(
        name="Talent & Skills",
        description="Availability and capability of AI talent and upskilling programs",
        weight=0.15,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Limited AI skills, heavy reliance on external resources",
                characteristics=[
                    "No dedicated AI team",
                    "Reliance on consultants or vendors",
                    "No AI training programs",
                    "Limited understanding of AI across organization"
                ],
                key_questions=[
                    "How many AI professionals are on staff?",
                    "What AI training is available?",
                    "How are AI skills gaps addressed?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Building initial AI team and capabilities",
                characteristics=[
                    "First AI hires being made",
                    "Basic AI training introduced",
                    "Mix of internal and external talent",
                    "Growing awareness of AI skills needed"
                ],
                key_questions=[
                    "What roles have been hired?",
                    "How many people have AI training?",
                    "What is the talent acquisition strategy?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Established AI team with defined roles and career paths",
                characteristics=[
                    "Dedicated AI/ML team in place",
                    "Clear role definitions and career paths",
                    "Structured training and upskilling programs",
                    "Mix of data scientists, ML engineers, and AI specialists"
                ],
                key_questions=[
                    "What is the AI team structure?",
                    "Are there career development paths?",
                    "How comprehensive is AI training?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Strong AI capabilities with cross-functional expertise",
                characteristics=[
                    "AI center of excellence established",
                    "Broad AI literacy across organization",
                    "Specialized expertise in key areas",
                    "Active talent pipeline and retention"
                ],
                key_questions=[
                    "How many employees have AI skills?",
                    "What specialized AI expertise exists?",
                    "How is AI talent retained?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Industry-leading AI talent with continuous innovation",
                characteristics=[
                    "Recognized as employer of choice for AI talent",
                    "Contributing to AI research and community",
                    "AI skills embedded throughout organization",
                    "Continuous learning culture"
                ],
                key_questions=[
                    "Is the company known for AI innovation?",
                    "What research contributions are made?",
                    "How pervasive are AI skills?"
                ]
            )
        }
    ),

    Dimension.USE_CASES: DimensionDefinition(
        name="AI Use Cases & Applications",
        description="Breadth, depth, and impact of AI implementations",
        weight=0.15,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Limited or no AI use cases in production",
                characteristics=[
                    "No AI in production systems",
                    "Exploratory proofs of concept only",
                    "Unclear business value",
                    "Point solutions without integration"
                ],
                key_questions=[
                    "What AI applications are in production?",
                    "What value have AI projects delivered?",
                    "How many use cases are being explored?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Initial AI deployments in limited areas",
                characteristics=[
                    "1-3 AI use cases in production",
                    "Focus on automation or efficiency",
                    "Localized to specific departments",
                    "Beginning to measure impact"
                ],
                key_questions=[
                    "Which departments use AI?",
                    "What types of problems are addressed?",
                    "How is impact measured?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Multiple AI use cases with documented value",
                characteristics=[
                    "5+ AI applications in production",
                    "Use cases across multiple business functions",
                    "Clear ROI demonstrated",
                    "Standardized deployment processes"
                ],
                key_questions=[
                    "How many AI use cases are live?",
                    "What business areas benefit from AI?",
                    "What ROI has been achieved?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Portfolio of AI applications driving business value",
                characteristics=[
                    "10+ AI use cases at scale",
                    "AI embedded in core business processes",
                    "Continuous optimization and improvement",
                    "Strong business outcomes and metrics"
                ],
                key_questions=[
                    "How is AI integrated into operations?",
                    "What are the flagship AI applications?",
                    "How are models monitored and improved?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="AI transforms business model and customer experience",
                characteristics=[
                    "AI central to product/service delivery",
                    "Innovative AI applications",
                    "AI-driven competitive advantage",
                    "Continuous experimentation and innovation"
                ],
                key_questions=[
                    "How does AI differentiate the business?",
                    "What innovative AI capabilities exist?",
                    "How is AI transforming the industry?"
                ]
            )
        }
    ),

    Dimension.GOVERNANCE: DimensionDefinition(
        name="AI Governance & Risk Management",
        description="Policies, processes, and controls for responsible AI deployment",
        weight=0.12,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No formal AI governance or risk management",
                characteristics=[
                    "No AI policies or standards",
                    "Unclear accountability for AI decisions",
                    "No risk assessment processes",
                    "Compliance risks not addressed"
                ],
                key_questions=[
                    "What AI governance exists?",
                    "Who is accountable for AI decisions?",
                    "How are AI risks managed?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Initial governance frameworks being developed",
                characteristics=[
                    "Basic AI policies drafted",
                    "Initial risk assessments conducted",
                    "Governance working group formed",
                    "Awareness of regulatory requirements"
                ],
                key_questions=[
                    "What policies are in place?",
                    "How are risks identified?",
                    "Who oversees AI governance?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Established governance framework with clear policies",
                characteristics=[
                    "Comprehensive AI governance policies",
                    "Risk assessment required for AI projects",
                    "Clear roles and responsibilities",
                    "Regular governance reviews"
                ],
                key_questions=[
                    "How comprehensive is the governance framework?",
                    "What approval processes exist?",
                    "How are policies enforced?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Proactive governance with integrated risk management",
                characteristics=[
                    "AI governance integrated with enterprise governance",
                    "Automated compliance monitoring",
                    "Regular audits and assessments",
                    "Incident response processes defined"
                ],
                key_questions=[
                    "How is governance integrated?",
                    "What monitoring is automated?",
                    "How are incidents handled?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Industry-leading governance with continuous improvement",
                characteristics=[
                    "Governance continuously optimized",
                    "Advanced risk modeling and mitigation",
                    "Thought leadership in responsible AI",
                    "Proactive regulatory engagement"
                ],
                key_questions=[
                    "How mature is the governance program?",
                    "What thought leadership is demonstrated?",
                    "How is governance evolving?"
                ]
            )
        }
    ),

    Dimension.ETHICS: DimensionDefinition(
        name="AI Ethics & Responsibility",
        description="Commitment to ethical AI principles and responsible practices",
        weight=0.10,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No formal ethical AI considerations",
                characteristics=[
                    "Ethics not systematically considered",
                    "No bias or fairness testing",
                    "Limited transparency in AI systems",
                    "No ethical review processes"
                ],
                key_questions=[
                    "Are ethical considerations part of AI development?",
                    "How is bias addressed?",
                    "What transparency exists?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Growing awareness of AI ethics",
                characteristics=[
                    "Initial ethics guidelines created",
                    "Basic fairness testing begun",
                    "Growing awareness of bias risks",
                    "Some transparency in AI decisions"
                ],
                key_questions=[
                    "What ethical guidelines exist?",
                    "How is fairness tested?",
                    "What bias mitigation is done?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Formal ethics framework with systematic review",
                characteristics=[
                    "AI ethics principles documented",
                    "Systematic bias and fairness testing",
                    "Ethics review board established",
                    "Explainability requirements defined"
                ],
                key_questions=[
                    "What are the AI ethics principles?",
                    "How are models tested for fairness?",
                    "What review processes exist?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Embedded ethical practices with ongoing monitoring",
                characteristics=[
                    "Ethics embedded in AI lifecycle",
                    "Continuous monitoring for bias/drift",
                    "Regular ethics audits conducted",
                    "Stakeholder engagement on ethics"
                ],
                key_questions=[
                    "How is ethics integrated into processes?",
                    "What ongoing monitoring exists?",
                    "How are stakeholders engaged?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Industry leadership in responsible AI",
                characteristics=[
                    "Recognized leader in AI ethics",
                    "Advanced fairness and explainability",
                    "Contributing to industry standards",
                    "Transparent public reporting"
                ],
                key_questions=[
                    "What ethical AI leadership is shown?",
                    "How advanced are fairness capabilities?",
                    "What industry contributions are made?"
                ]
            )
        }
    ),

    Dimension.ROI_MEASUREMENT: DimensionDefinition(
        name="ROI Measurement & Value Realization",
        description="Ability to measure, track, and optimize AI business value",
        weight=0.13,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No systematic ROI measurement for AI initiatives",
                characteristics=[
                    "ROI not tracked or measured",
                    "No business metrics defined",
                    "Unclear value realization",
                    "Cost of AI unknown"
                ],
                key_questions=[
                    "How is AI ROI measured?",
                    "What business value has been realized?",
                    "What are AI costs?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Initial attempts to measure AI value",
                characteristics=[
                    "Basic metrics tracked for some projects",
                    "Initial ROI calculations attempted",
                    "Beginning to understand costs",
                    "Some business impact documented"
                ],
                key_questions=[
                    "What metrics are tracked?",
                    "How is business impact measured?",
                    "What ROI has been calculated?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Systematic ROI measurement with clear metrics",
                characteristics=[
                    "Standardized ROI framework in place",
                    "Business KPIs defined for AI projects",
                    "Cost tracking and attribution",
                    "Regular value reporting"
                ],
                key_questions=[
                    "What is the ROI measurement framework?",
                    "How are costs attributed?",
                    "What value has been delivered?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Comprehensive value management with optimization",
                characteristics=[
                    "Real-time ROI dashboards",
                    "Value optimization processes",
                    "Portfolio-level value tracking",
                    "Strong business case discipline"
                ],
                key_questions=[
                    "How is value optimized?",
                    "What dashboards exist?",
                    "How is portfolio ROI managed?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Advanced value realization with predictive ROI",
                characteristics=[
                    "Predictive ROI modeling",
                    "Continuous value optimization",
                    "Industry-leading returns on AI",
                    "AI value integrated into financial planning"
                ],
                key_questions=[
                    "How sophisticated is ROI modeling?",
                    "What returns are being achieved?",
                    "How is AI value forecasted?"
                ]
            )
        }
    ),

    Dimension.TECH_STACK: DimensionDefinition(
        name="Technology Stack & Infrastructure",
        description="Maturity of AI/ML tools, platforms, and technical infrastructure",
        weight=0.15,
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Limited or no dedicated AI infrastructure",
                characteristics=[
                    "No ML platforms or tools",
                    "Development on local machines",
                    "No model versioning or tracking",
                    "Manual deployment processes"
                ],
                key_questions=[
                    "What AI/ML tools are in use?",
                    "How are models developed and deployed?",
                    "What infrastructure exists?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic AI tools and infrastructure emerging",
                characteristics=[
                    "Cloud-based development environments",
                    "Basic ML tools adopted",
                    "Initial experiment tracking",
                    "Ad-hoc deployment approaches"
                ],
                key_questions=[
                    "What ML platforms are used?",
                    "How are experiments tracked?",
                    "What deployment methods exist?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Standardized ML platform with clear processes",
                characteristics=[
                    "Enterprise ML platform deployed",
                    "Model versioning and registry",
                    "Standardized deployment pipelines",
                    "Basic MLOps practices in place"
                ],
                key_questions=[
                    "What is the ML platform architecture?",
                    "How are models versioned?",
                    "What MLOps practices exist?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Advanced MLOps with automation and monitoring",
                characteristics=[
                    "Automated ML pipelines",
                    "Comprehensive model monitoring",
                    "A/B testing and experimentation platform",
                    "Feature store implemented"
                ],
                key_questions=[
                    "How automated are ML workflows?",
                    "What monitoring capabilities exist?",
                    "How is experimentation managed?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Cutting-edge AI infrastructure with continuous innovation",
                characteristics=[
                    "AutoML and automated optimization",
                    "Real-time model serving at scale",
                    "Advanced observability and explainability",
                    "Contributing to open-source ML tools"
                ],
                key_questions=[
                    "How advanced is the ML infrastructure?",
                    "What scale is supported?",
                    "What innovation is demonstrated?"
                ]
            )
        }
    )
}


class IndustrySpecificCriteria(BaseModel):
    """Additional criteria for industry-specific assessments"""
    industry: str
    additional_dimensions: Dict[str, str]
    regulatory_requirements: List[str]
    key_use_cases: List[str]


# Industry-specific templates
INDUSTRY_TEMPLATES = {
    "healthcare": IndustrySpecificCriteria(
        industry="Healthcare",
        additional_dimensions={
            "regulatory_compliance": "HIPAA, FDA, clinical validation requirements",
            "clinical_integration": "EHR integration, clinical workflows, provider adoption"
        },
        regulatory_requirements=["HIPAA compliance", "FDA clearance for medical AI", "Clinical validation"],
        key_use_cases=["Diagnostic imaging", "Clinical decision support", "Patient risk prediction", "Drug discovery"]
    ),
    "finance": IndustrySpecificCriteria(
        industry="Financial Services",
        additional_dimensions={
            "regulatory_compliance": "Fair lending, model risk management, explainability",
            "fraud_prevention": "Real-time fraud detection, AML capabilities"
        },
        regulatory_requirements=["Fair lending compliance", "Model risk management", "Explainability requirements"],
        key_use_cases=["Fraud detection", "Credit risk modeling", "Algorithmic trading", "Customer service automation"]
    ),
    "retail": IndustrySpecificCriteria(
        industry="Retail & E-commerce",
        additional_dimensions={
            "customer_experience": "Personalization, recommendation engines",
            "supply_chain": "Demand forecasting, inventory optimization"
        },
        regulatory_requirements=["Data privacy (GDPR, CCPA)", "Consumer protection"],
        key_use_cases=["Personalization", "Demand forecasting", "Dynamic pricing", "Visual search"]
    ),
    "manufacturing": IndustrySpecificCriteria(
        industry="Manufacturing",
        additional_dimensions={
            "iot_integration": "Sensor data, edge AI, predictive maintenance",
            "quality_control": "Computer vision for defect detection"
        },
        regulatory_requirements=["Safety standards", "Quality certifications"],
        key_use_cases=["Predictive maintenance", "Quality inspection", "Supply chain optimization", "Process automation"]
    )
}


def get_maturity_level(score: float) -> MaturityLevel:
    """Determine maturity level based on numerical score (0-100)"""
    if score <= 20:
        return MaturityLevel.INITIAL
    elif score <= 40:
        return MaturityLevel.DEVELOPING
    elif score <= 60:
        return MaturityLevel.DEFINED
    elif score <= 80:
        return MaturityLevel.MANAGED
    else:
        return MaturityLevel.OPTIMIZING
