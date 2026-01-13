"""
Digital Presence Assessment Framework
Defines SEO, AEO (Answer Engine Optimization), and CRO dimensions with 5-level maturity scale
"""

from enum import Enum
from typing import Dict, List, Tuple
from pydantic import BaseModel


class MaturityLevel(str, Enum):
    INITIAL = "initial"
    DEVELOPING = "developing"
    DEFINED = "defined"
    MANAGED = "managed"
    OPTIMIZING = "optimizing"


class DigitalPresenceDimension(str, Enum):
    # SEO Dimensions
    TECHNICAL_SEO = "technical_seo"
    CONTENT_QUALITY = "content_quality"
    ON_PAGE_SEO = "on_page_seo"

    # AEO Dimensions
    STRUCTURED_DATA = "structured_data"
    AI_CONTENT_READABILITY = "ai_content_readability"
    FAQ_OPTIMIZATION = "faq_optimization"

    # CRO Dimensions
    CONVERSION_ELEMENTS = "conversion_elements"
    TRUST_SIGNALS = "trust_signals"


class LevelCriteria(BaseModel):
    level: MaturityLevel
    score_range: Tuple[int, int]
    description: str
    characteristics: List[str]
    key_questions: List[str]


class DimensionDefinition(BaseModel):
    name: str
    description: str
    weight: float
    category: str  # SEO, AEO, or CRO
    levels: Dict[MaturityLevel, LevelCriteria]


# Digital Presence Maturity Framework
DIGITAL_PRESENCE_FRAMEWORK: Dict[DigitalPresenceDimension, DimensionDefinition] = {
    # ============== SEO DIMENSIONS ==============
    DigitalPresenceDimension.TECHNICAL_SEO: DimensionDefinition(
        name="Technical SEO",
        description="Foundation of search visibility: meta tags, canonicals, site structure, mobile-friendliness",
        weight=0.15,
        category="SEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Critical technical issues hindering search visibility",
                characteristics=[
                    "Missing or duplicate title tags",
                    "No meta descriptions",
                    "Missing canonical tags",
                    "Broken internal links"
                ],
                key_questions=[
                    "Are title and meta description present on all pages?",
                    "Is there a canonical URL defined?",
                    "Are there broken links or 404 errors?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic technical SEO in place with room for improvement",
                characteristics=[
                    "Title tags present but not optimized",
                    "Meta descriptions too short or generic",
                    "Some pages missing canonicals",
                    "Inconsistent URL structure"
                ],
                key_questions=[
                    "Are titles unique and descriptive?",
                    "Are meta descriptions compelling?",
                    "Is URL structure clean and logical?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Solid technical foundation with standard optimizations",
                characteristics=[
                    "Optimized title tags with keywords",
                    "Compelling meta descriptions",
                    "Proper canonical implementation",
                    "Clean URL structure"
                ],
                key_questions=[
                    "Are Open Graph tags implemented?",
                    "Is the site mobile-responsive?",
                    "Are redirects handled properly?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Advanced technical SEO with monitoring and optimization",
                characteristics=[
                    "Complete Open Graph and Twitter cards",
                    "Mobile-first design",
                    "XML sitemap present",
                    "Robots.txt properly configured"
                ],
                key_questions=[
                    "Is page speed optimized?",
                    "Are hreflang tags used for international content?",
                    "Is HTTPS enforced?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Best-in-class technical SEO with continuous improvement",
                characteristics=[
                    "Excellent Core Web Vitals",
                    "Perfect mobile experience",
                    "Advanced structured data",
                    "Comprehensive technical monitoring"
                ],
                key_questions=[
                    "Are Core Web Vitals in green zone?",
                    "Is there automated technical SEO monitoring?",
                    "Are all crawl issues resolved?"
                ]
            )
        }
    ),

    DigitalPresenceDimension.CONTENT_QUALITY: DimensionDefinition(
        name="Content Quality",
        description="Depth, relevance, and value of website content for users and search engines",
        weight=0.15,
        category="SEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Thin or low-quality content",
                characteristics=[
                    "Very little text content",
                    "No clear value proposition",
                    "Generic or duplicate content",
                    "No content hierarchy"
                ],
                key_questions=[
                    "Is there substantial text content?",
                    "Is the content original?",
                    "Does it provide value to visitors?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic content present but lacking depth",
                characteristics=[
                    "Some original content",
                    "Basic product/service descriptions",
                    "Limited supporting content",
                    "Minimal keyword optimization"
                ],
                key_questions=[
                    "Is content comprehensive?",
                    "Are keywords naturally integrated?",
                    "Is there supporting content (blog, resources)?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Quality content with clear organization",
                characteristics=[
                    "Well-written original content",
                    "Clear content hierarchy",
                    "Keyword-optimized pages",
                    "Regular content updates"
                ],
                key_questions=[
                    "Is content well-structured with headings?",
                    "Are there multimedia elements?",
                    "Is content updated regularly?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Strategic content with clear topical authority",
                characteristics=[
                    "Comprehensive topic coverage",
                    "Expert-level content depth",
                    "Internal linking strategy",
                    "Content clusters and pillar pages"
                ],
                key_questions=[
                    "Does content demonstrate expertise?",
                    "Is there a content strategy?",
                    "Are topics comprehensively covered?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Industry-leading content authority",
                characteristics=[
                    "Thought leadership content",
                    "Comprehensive resource library",
                    "Data-driven content optimization",
                    "Multi-format content (video, interactive)"
                ],
                key_questions=[
                    "Is the site a go-to resource in its niche?",
                    "Is content performance tracked and optimized?",
                    "Are there unique data or insights?"
                ]
            )
        }
    ),

    DigitalPresenceDimension.ON_PAGE_SEO: DimensionDefinition(
        name="On-Page SEO",
        description="Heading structure, internal linking, and page-level optimization",
        weight=0.10,
        category="SEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Poor on-page optimization",
                characteristics=[
                    "Missing or multiple H1 tags",
                    "No heading hierarchy",
                    "No internal links",
                    "Images without alt text"
                ],
                key_questions=[
                    "Is there exactly one H1 per page?",
                    "Are headings properly nested?",
                    "Do images have alt text?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic on-page elements present",
                characteristics=[
                    "H1 present but not optimized",
                    "Some heading structure",
                    "Minimal internal linking",
                    "Some images with alt text"
                ],
                key_questions=[
                    "Are H1 tags keyword-optimized?",
                    "Is there logical heading hierarchy?",
                    "Are key pages internally linked?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Proper on-page structure",
                characteristics=[
                    "Optimized H1 tags",
                    "Clear H2-H6 hierarchy",
                    "Strategic internal linking",
                    "Descriptive alt text on images"
                ],
                key_questions=[
                    "Is heading structure logical and complete?",
                    "Do internal links use descriptive anchor text?",
                    "Are images optimized for SEO?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Advanced on-page optimization",
                characteristics=[
                    "Keyword-rich headings throughout",
                    "Comprehensive internal linking",
                    "Table of contents for long content",
                    "Optimized image filenames and alt text"
                ],
                key_questions=[
                    "Is there a deliberate internal linking strategy?",
                    "Are long-form pages well-structured?",
                    "Is every on-page element optimized?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Best-in-class on-page SEO",
                characteristics=[
                    "Perfect heading structure on all pages",
                    "Contextual internal linking throughout",
                    "Breadcrumbs and navigation optimization",
                    "Advanced on-page features (jump links, etc.)"
                ],
                key_questions=[
                    "Is on-page SEO consistently excellent?",
                    "Are all best practices implemented?",
                    "Is there continuous on-page optimization?"
                ]
            )
        }
    ),

    # ============== AEO DIMENSIONS ==============
    DigitalPresenceDimension.STRUCTURED_DATA: DimensionDefinition(
        name="Structured Data",
        description="Schema.org markup enabling AI and search engines to understand content",
        weight=0.20,
        category="AEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No structured data implementation",
                characteristics=[
                    "No JSON-LD or microdata",
                    "No schema.org markup",
                    "Content not machine-readable",
                    "No rich snippet eligibility"
                ],
                key_questions=[
                    "Is there any JSON-LD on the page?",
                    "Is there any microdata or RDFa?",
                    "Can search engines understand the content type?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic structured data present",
                characteristics=[
                    "Organization schema only",
                    "Incomplete schema properties",
                    "Missing key schema types",
                    "Validation errors present"
                ],
                key_questions=[
                    "Is Organization schema complete?",
                    "Are there schema validation errors?",
                    "Are appropriate schema types used?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Multiple schema types implemented",
                characteristics=[
                    "Organization and WebSite schema",
                    "Page-specific schemas (Product, Article)",
                    "Valid schema without errors",
                    "Basic breadcrumb schema"
                ],
                key_questions=[
                    "Are multiple relevant schemas used?",
                    "Is schema validation clean?",
                    "Are breadcrumbs marked up?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Comprehensive schema ecosystem",
                characteristics=[
                    "FAQ and HowTo schemas",
                    "Product/Service schemas with reviews",
                    "Event and LocalBusiness where relevant",
                    "Sitelinks search box"
                ],
                key_questions=[
                    "Is FAQPage schema implemented?",
                    "Are products/services fully marked up?",
                    "Is there review/rating schema?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="AI-optimized structured data",
                characteristics=[
                    "Speakable schema for voice search",
                    "Complete entity relationships",
                    "VideoObject and ImageObject schemas",
                    "Custom schema extensions where appropriate"
                ],
                key_questions=[
                    "Is speakable content marked up?",
                    "Are entities clearly defined?",
                    "Is media content fully marked up?"
                ]
            )
        }
    ),

    DigitalPresenceDimension.AI_CONTENT_READABILITY: DimensionDefinition(
        name="AI Content Readability",
        description="How well content is structured for AI systems to extract and cite",
        weight=0.15,
        category="AEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Content not optimized for AI extraction",
                characteristics=[
                    "Walls of unbroken text",
                    "No clear definitions",
                    "Ambiguous entity references",
                    "Poor content chunking"
                ],
                key_questions=[
                    "Is content well-chunked?",
                    "Are key terms clearly defined?",
                    "Can AI extract clear answers?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic content structure",
                characteristics=[
                    "Some paragraph breaks",
                    "Occasional definitions",
                    "Limited use of lists",
                    "Basic content organization"
                ],
                key_questions=[
                    "Are paragraphs reasonably sized?",
                    "Are there bulleted/numbered lists?",
                    "Is there some content organization?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Good AI readability",
                characteristics=[
                    "Well-structured paragraphs",
                    "Clear topic sentences",
                    "Effective use of lists",
                    "Defined terminology"
                ],
                key_questions=[
                    "Does each section have clear topics?",
                    "Are technical terms explained?",
                    "Is content scannable?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="AI-friendly content patterns",
                characteristics=[
                    "Clear entity definitions",
                    "Semantic relationships explicit",
                    "Summary sections",
                    "Key takeaways highlighted"
                ],
                key_questions=[
                    "Are entities clearly defined?",
                    "Are relationships between concepts clear?",
                    "Are there summary/takeaway sections?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Optimized for AI citation",
                characteristics=[
                    "Quotable, citable sentences",
                    "Fact-based, verifiable claims",
                    "Expert attribution",
                    "Comprehensive yet concise answers"
                ],
                key_questions=[
                    "Can AI directly quote answers?",
                    "Are claims backed by evidence?",
                    "Is expertise clearly demonstrated?"
                ]
            )
        }
    ),

    DigitalPresenceDimension.FAQ_OPTIMIZATION: DimensionDefinition(
        name="FAQ Optimization",
        description="Question-and-answer patterns that AI assistants can extract",
        weight=0.10,
        category="AEO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No FAQ or Q&A content",
                characteristics=[
                    "No FAQ section",
                    "No question-based content",
                    "No structured Q&A",
                    "No answer patterns"
                ],
                key_questions=[
                    "Is there any FAQ content?",
                    "Are there question-style headings?",
                    "Is there Q&A structured content?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic FAQ present",
                characteristics=[
                    "Simple FAQ section",
                    "Limited questions covered",
                    "No schema markup",
                    "Basic text format"
                ],
                key_questions=[
                    "Is FAQ content comprehensive?",
                    "Are common questions answered?",
                    "Is FAQ easy to find?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Structured FAQ implementation",
                characteristics=[
                    "Organized FAQ categories",
                    "Expandable/accordion format",
                    "FAQPage schema markup",
                    "Keyword-optimized questions"
                ],
                key_questions=[
                    "Is FAQPage schema implemented?",
                    "Are FAQs categorized logically?",
                    "Do FAQs match search queries?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Comprehensive Q&A strategy",
                characteristics=[
                    "FAQs on relevant pages throughout site",
                    "HowTo content patterns",
                    "Question-based headings in content",
                    "People Also Ask optimization"
                ],
                key_questions=[
                    "Are FAQs distributed across the site?",
                    "Is there HowTo content?",
                    "Do headings use question format?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="AI-optimized Q&A ecosystem",
                characteristics=[
                    "Complete FAQPage schema coverage",
                    "Direct answer boxes",
                    "Voice search optimized answers",
                    "Continuous FAQ expansion from queries"
                ],
                key_questions=[
                    "Are answers optimized for voice?",
                    "Is FAQ content data-driven?",
                    "Are featured snippets targeted?"
                ]
            )
        }
    ),

    # ============== CRO DIMENSIONS ==============
    DigitalPresenceDimension.CONVERSION_ELEMENTS: DimensionDefinition(
        name="Conversion Elements",
        description="Call-to-actions, forms, and conversion pathway optimization",
        weight=0.10,
        category="CRO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="Missing or ineffective conversion elements",
                characteristics=[
                    "No clear CTAs",
                    "No contact forms",
                    "Unclear next steps",
                    "No conversion pathway"
                ],
                key_questions=[
                    "Are there clear call-to-actions?",
                    "Is there a contact/signup form?",
                    "Can users easily convert?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic conversion elements present",
                characteristics=[
                    "Some CTAs present",
                    "Basic contact form",
                    "Limited conversion options",
                    "CTAs not prominent"
                ],
                key_questions=[
                    "Are CTAs visible?",
                    "Is the form easy to complete?",
                    "Are conversion options clear?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Clear conversion pathways",
                characteristics=[
                    "Prominent CTAs on key pages",
                    "User-friendly forms",
                    "Multiple conversion options",
                    "Clear value propositions"
                ],
                key_questions=[
                    "Are CTAs action-oriented?",
                    "Are forms optimized (minimal fields)?",
                    "Is the value proposition clear?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Optimized conversion funnel",
                characteristics=[
                    "Strategic CTA placement",
                    "Multi-step forms where appropriate",
                    "Exit-intent captures",
                    "A/B tested elements"
                ],
                key_questions=[
                    "Is CTA placement data-driven?",
                    "Are there micro-conversions?",
                    "Is the funnel optimized?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Best-in-class conversion optimization",
                characteristics=[
                    "Personalized CTAs",
                    "Smart form pre-filling",
                    "Real-time conversion analytics",
                    "Continuous optimization"
                ],
                key_questions=[
                    "Is personalization used?",
                    "Is conversion continuously optimized?",
                    "Are all friction points addressed?"
                ]
            )
        }
    ),

    DigitalPresenceDimension.TRUST_SIGNALS: DimensionDefinition(
        name="Trust Signals",
        description="Testimonials, certifications, and credibility indicators",
        weight=0.05,
        category="CRO",
        levels={
            MaturityLevel.INITIAL: LevelCriteria(
                level=MaturityLevel.INITIAL,
                score_range=(0, 20),
                description="No trust signals present",
                characteristics=[
                    "No testimonials or reviews",
                    "No certifications shown",
                    "No social proof",
                    "No security indicators"
                ],
                key_questions=[
                    "Are there any testimonials?",
                    "Are credentials displayed?",
                    "Is there social proof?"
                ]
            ),
            MaturityLevel.DEVELOPING: LevelCriteria(
                level=MaturityLevel.DEVELOPING,
                score_range=(21, 40),
                description="Basic trust elements",
                characteristics=[
                    "Few testimonials",
                    "Basic company info",
                    "Limited social proof",
                    "Basic security badges"
                ],
                key_questions=[
                    "Are testimonials authentic?",
                    "Is company info complete?",
                    "Are security measures visible?"
                ]
            ),
            MaturityLevel.DEFINED: LevelCriteria(
                level=MaturityLevel.DEFINED,
                score_range=(41, 60),
                description="Credible trust presence",
                characteristics=[
                    "Multiple testimonials",
                    "Client logos displayed",
                    "Industry certifications",
                    "Clear contact information"
                ],
                key_questions=[
                    "Are testimonials diverse?",
                    "Are notable clients shown?",
                    "Are certifications current?"
                ]
            ),
            MaturityLevel.MANAGED: LevelCriteria(
                level=MaturityLevel.MANAGED,
                score_range=(61, 80),
                description="Comprehensive trust portfolio",
                characteristics=[
                    "Video testimonials",
                    "Case studies",
                    "Third-party reviews integration",
                    "Press mentions"
                ],
                key_questions=[
                    "Are there detailed case studies?",
                    "Are third-party reviews shown?",
                    "Is press coverage highlighted?"
                ]
            ),
            MaturityLevel.OPTIMIZING: LevelCriteria(
                level=MaturityLevel.OPTIMIZING,
                score_range=(81, 100),
                description="Industry-leading credibility",
                characteristics=[
                    "Real-time review feeds",
                    "Awards and recognition",
                    "Thought leadership visibility",
                    "Complete transparency"
                ],
                key_questions=[
                    "Is social proof real-time?",
                    "Are awards prominently displayed?",
                    "Is the brand a recognized leader?"
                ]
            )
        }
    )
}


def get_digital_presence_maturity_level(score: float) -> MaturityLevel:
    """Convert a numerical score to a maturity level"""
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


# Dimension labels for frontend display
DIGITAL_PRESENCE_DIMENSION_LABELS = {
    "technical_seo": "Technical SEO",
    "content_quality": "Content Quality",
    "on_page_seo": "On-Page SEO",
    "structured_data": "Structured Data",
    "ai_content_readability": "AI Readability",
    "faq_optimization": "FAQ Optimization",
    "conversion_elements": "Conversion Elements",
    "trust_signals": "Trust Signals"
}

# Category groupings for UI
DIMENSION_CATEGORIES = {
    "SEO": ["technical_seo", "content_quality", "on_page_seo"],
    "AEO": ["structured_data", "ai_content_readability", "faq_optimization"],
    "CRO": ["conversion_elements", "trust_signals"]
}
