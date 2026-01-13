"""
Page Analysis Agent for Digital Presence Assessment
Uses LangGraph ReAct agent with HTML analysis tools for SEO/AEO/CRO evaluation
"""

import re
import json
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from app.models.digital_presence_framework import (
    DIGITAL_PRESENCE_FRAMEWORK,
    DigitalPresenceDimension,
    MaturityLevel,
    get_digital_presence_maturity_level
)


class PageAnalysisAgent:
    """Agent specialized in analyzing web pages for SEO, AEO, and CRO"""

    def __init__(self, anthropic_api_key: str):
        self.anthropic_api_key = anthropic_api_key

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
        """Create tools for page analysis"""

        @tool
        def fetch_page_html(url: str) -> str:
            """Fetch HTML content from a URL for analysis.

            Args:
                url: Full URL to fetch (https://example.com)

            Returns:
                Cleaned HTML string with scripts/styles removed, or error message
            """
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (compatible; EidraBot/1.0; +https://eidra.ai)',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5'
                }
                response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, 'lxml')

                # Remove scripts, styles, and comments
                for tag in soup(['script', 'style', 'noscript', 'iframe']):
                    tag.decompose()

                # Remove comments
                for comment in soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--')):
                    comment.extract()

                return str(soup)[:50000]  # Limit size

            except requests.Timeout:
                return f"Error: Request timed out for {url}"
            except requests.RequestException as e:
                return f"Error fetching {url}: {str(e)}"

        @tool
        def analyze_meta_tags(html: str) -> str:
            """Analyze meta tags, title, and Open Graph data for SEO.

            Args:
                html: HTML content to analyze

            Returns:
                Structured analysis of meta tags
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "title": {},
                    "meta_description": {},
                    "canonical": None,
                    "open_graph": {},
                    "twitter_cards": {},
                    "robots": None,
                    "viewport": None,
                    "issues": []
                }

                # Title tag
                title_tag = soup.find('title')
                if title_tag:
                    title_text = title_tag.get_text(strip=True)
                    results["title"] = {
                        "present": True,
                        "content": title_text,
                        "length": len(title_text),
                        "optimal": 30 <= len(title_text) <= 60
                    }
                else:
                    results["title"] = {"present": False}
                    results["issues"].append("Missing title tag")

                # Meta description
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                if meta_desc and meta_desc.get('content'):
                    desc_content = meta_desc['content']
                    results["meta_description"] = {
                        "present": True,
                        "content": desc_content[:200],
                        "length": len(desc_content),
                        "optimal": 120 <= len(desc_content) <= 160
                    }
                else:
                    results["meta_description"] = {"present": False}
                    results["issues"].append("Missing meta description")

                # Canonical
                canonical = soup.find('link', attrs={'rel': 'canonical'})
                if canonical:
                    results["canonical"] = canonical.get('href')
                else:
                    results["issues"].append("Missing canonical tag")

                # Open Graph tags
                og_tags = soup.find_all('meta', attrs={'property': re.compile(r'^og:')})
                for tag in og_tags:
                    prop = tag.get('property', '').replace('og:', '')
                    results["open_graph"][prop] = tag.get('content', '')[:200]

                if not results["open_graph"]:
                    results["issues"].append("Missing Open Graph tags")

                # Twitter cards
                twitter_tags = soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')})
                for tag in twitter_tags:
                    prop = tag.get('name', '').replace('twitter:', '')
                    results["twitter_cards"][prop] = tag.get('content', '')[:200]

                # Robots
                robots = soup.find('meta', attrs={'name': 'robots'})
                if robots:
                    results["robots"] = robots.get('content')

                # Viewport
                viewport = soup.find('meta', attrs={'name': 'viewport'})
                if viewport:
                    results["viewport"] = viewport.get('content')
                else:
                    results["issues"].append("Missing viewport meta tag")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing meta tags: {str(e)}"

        @tool
        def analyze_headings(html: str) -> str:
            """Analyze heading structure (H1-H6) for SEO and content hierarchy.

            Args:
                html: HTML content to analyze

            Returns:
                Heading hierarchy analysis
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "h1_count": 0,
                    "h1_content": [],
                    "heading_hierarchy": [],
                    "issues": [],
                    "heading_counts": {"h1": 0, "h2": 0, "h3": 0, "h4": 0, "h5": 0, "h6": 0}
                }

                # Find all headings
                for level in range(1, 7):
                    headings = soup.find_all(f'h{level}')
                    results["heading_counts"][f"h{level}"] = len(headings)

                    for h in headings:
                        text = h.get_text(strip=True)[:100]
                        results["heading_hierarchy"].append({
                            "level": level,
                            "text": text
                        })

                        if level == 1:
                            results["h1_content"].append(text)

                results["h1_count"] = results["heading_counts"]["h1"]

                # Check for issues
                if results["h1_count"] == 0:
                    results["issues"].append("Missing H1 tag")
                elif results["h1_count"] > 1:
                    results["issues"].append(f"Multiple H1 tags ({results['h1_count']})")

                if results["heading_counts"]["h2"] == 0 and results["heading_counts"]["h3"] > 0:
                    results["issues"].append("H3 used without H2 (broken hierarchy)")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing headings: {str(e)}"

        @tool
        def analyze_schema_markup(html: str) -> str:
            """Analyze structured data (JSON-LD, microdata) for AEO.

            Args:
                html: HTML content to analyze

            Returns:
                Schema.org markup analysis
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "json_ld": [],
                    "microdata_types": [],
                    "rdfa_detected": False,
                    "schema_types_found": [],
                    "issues": [],
                    "aeo_score_factors": []
                }

                # Find JSON-LD scripts
                json_ld_scripts = soup.find_all('script', type='application/ld+json')
                for script in json_ld_scripts:
                    try:
                        data = json.loads(script.string)
                        if isinstance(data, list):
                            for item in data:
                                if '@type' in item:
                                    results["schema_types_found"].append(item['@type'])
                                    results["json_ld"].append({
                                        "type": item['@type'],
                                        "properties": list(item.keys())[:10]
                                    })
                        elif isinstance(data, dict):
                            if '@type' in data:
                                results["schema_types_found"].append(data['@type'])
                                results["json_ld"].append({
                                    "type": data['@type'],
                                    "properties": list(data.keys())[:10]
                                })
                            # Handle @graph
                            if '@graph' in data:
                                for item in data['@graph']:
                                    if '@type' in item:
                                        results["schema_types_found"].append(item['@type'])
                                        results["json_ld"].append({
                                            "type": item['@type'],
                                            "properties": list(item.keys())[:10]
                                        })
                    except json.JSONDecodeError:
                        results["issues"].append("Invalid JSON-LD syntax detected")

                # Check for microdata
                microdata_items = soup.find_all(attrs={'itemtype': True})
                for item in microdata_items:
                    itemtype = item.get('itemtype', '')
                    if 'schema.org' in itemtype:
                        schema_type = itemtype.split('/')[-1]
                        results["microdata_types"].append(schema_type)
                        results["schema_types_found"].append(schema_type)

                # Check for RDFa
                if soup.find(attrs={'typeof': True}) or soup.find(attrs={'property': True}):
                    results["rdfa_detected"] = True

                # AEO scoring factors
                important_schemas = ['Organization', 'WebSite', 'FAQPage', 'HowTo', 'Product', 'Article', 'LocalBusiness']
                for schema in important_schemas:
                    if schema in results["schema_types_found"]:
                        results["aeo_score_factors"].append(f"{schema} schema found")

                if 'FAQPage' in results["schema_types_found"]:
                    results["aeo_score_factors"].append("FAQPage schema excellent for AI answer extraction")
                if 'HowTo' in results["schema_types_found"]:
                    results["aeo_score_factors"].append("HowTo schema helps AI understand procedures")

                # Issues
                if not results["json_ld"] and not results["microdata_types"]:
                    results["issues"].append("No structured data found")

                if 'Organization' not in results["schema_types_found"]:
                    results["issues"].append("Missing Organization schema")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing schema markup: {str(e)}"

        @tool
        def analyze_faq_patterns(html: str) -> str:
            """Identify FAQ sections and Q&A patterns for AEO optimization.

            Args:
                html: HTML content to analyze

            Returns:
                FAQ and Q&A pattern analysis
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "faq_sections_found": [],
                    "qa_patterns": [],
                    "faq_schema_present": False,
                    "details_summary_elements": 0,
                    "question_headings": [],
                    "issues": [],
                    "aeo_recommendations": []
                }

                # Check for FAQPage schema
                json_ld_scripts = soup.find_all('script', type='application/ld+json')
                for script in json_ld_scripts:
                    try:
                        data = json.loads(script.string)
                        if isinstance(data, dict) and data.get('@type') == 'FAQPage':
                            results["faq_schema_present"] = True
                        if isinstance(data, dict) and '@graph' in data:
                            for item in data['@graph']:
                                if item.get('@type') == 'FAQPage':
                                    results["faq_schema_present"] = True
                    except:
                        pass

                # Find FAQ sections by common patterns
                faq_patterns = ['faq', 'frequently-asked', 'questions', 'q-and-a', 'qa']
                for section in soup.find_all(['section', 'div', 'article']):
                    section_id = section.get('id', '').lower()
                    section_class = ' '.join(section.get('class', [])).lower()
                    if any(p in section_id or p in section_class for p in faq_patterns):
                        results["faq_sections_found"].append({
                            "element": section.name,
                            "id": section.get('id'),
                            "class": section.get('class')
                        })

                # Find details/summary elements (accordion patterns)
                details_elements = soup.find_all('details')
                results["details_summary_elements"] = len(details_elements)
                for detail in details_elements[:5]:
                    summary = detail.find('summary')
                    if summary:
                        results["qa_patterns"].append({
                            "type": "accordion",
                            "question": summary.get_text(strip=True)[:100]
                        })

                # Find question-style headings
                question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which', 'can', 'do', 'does', 'is', 'are']
                for heading in soup.find_all(['h2', 'h3', 'h4']):
                    text = heading.get_text(strip=True).lower()
                    if text.endswith('?') or any(text.startswith(q) for q in question_words):
                        results["question_headings"].append({
                            "level": heading.name,
                            "text": heading.get_text(strip=True)[:100]
                        })

                # Issues and recommendations
                if not results["faq_schema_present"] and (results["faq_sections_found"] or results["question_headings"]):
                    results["issues"].append("FAQ content found but FAQPage schema not implemented")
                    results["aeo_recommendations"].append("Add FAQPage schema to existing FAQ content")

                if not results["faq_sections_found"] and not results["question_headings"]:
                    results["aeo_recommendations"].append("Consider adding FAQ section for common questions")

                if results["details_summary_elements"] == 0 and results["faq_sections_found"]:
                    results["aeo_recommendations"].append("Consider using accordion (details/summary) for better UX")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing FAQ patterns: {str(e)}"

        @tool
        def analyze_conversion_elements(html: str) -> str:
            """Analyze CTAs, forms, and conversion elements for CRO.

            Args:
                html: HTML content to analyze

            Returns:
                Conversion element analysis
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "ctas": [],
                    "forms": [],
                    "buttons": [],
                    "contact_info": {},
                    "pricing_sections": False,
                    "issues": [],
                    "cro_score_factors": []
                }

                # Find forms
                forms = soup.find_all('form')
                for form in forms:
                    form_data = {
                        "action": form.get('action', ''),
                        "method": form.get('method', 'get'),
                        "field_count": len(form.find_all(['input', 'textarea', 'select'])),
                        "has_submit": bool(form.find('button', type='submit') or form.find('input', type='submit'))
                    }
                    results["forms"].append(form_data)

                if results["forms"]:
                    results["cro_score_factors"].append(f"Found {len(results['forms'])} form(s)")

                # Find CTA buttons
                cta_keywords = ['sign up', 'get started', 'start', 'try', 'buy', 'purchase', 'subscribe',
                               'contact', 'demo', 'free trial', 'learn more', 'download', 'register']
                buttons = soup.find_all(['button', 'a'])
                for btn in buttons:
                    text = btn.get_text(strip=True).lower()
                    classes = ' '.join(btn.get('class', [])).lower()
                    if any(kw in text for kw in cta_keywords) or 'cta' in classes or 'btn-primary' in classes:
                        results["ctas"].append({
                            "text": btn.get_text(strip=True)[:50],
                            "href": btn.get('href', ''),
                            "type": btn.name
                        })

                if results["ctas"]:
                    results["cro_score_factors"].append(f"Found {len(results['ctas'])} CTA(s)")

                # Find all buttons
                all_buttons = soup.find_all('button')
                results["buttons"] = len(all_buttons)

                # Contact information
                # Email
                email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
                text_content = soup.get_text()
                emails = re.findall(email_pattern, text_content)
                if emails:
                    results["contact_info"]["email"] = emails[0]

                # Phone
                phone_pattern = r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]{7,}'
                phones = re.findall(phone_pattern, text_content)
                if phones:
                    results["contact_info"]["phone"] = phones[0] if phones else None

                # Check for pricing sections
                pricing_keywords = ['pricing', 'plans', 'price', 'cost', 'subscription']
                for section in soup.find_all(['section', 'div']):
                    section_id = section.get('id', '').lower()
                    section_class = ' '.join(section.get('class', [])).lower()
                    if any(p in section_id or p in section_class for p in pricing_keywords):
                        results["pricing_sections"] = True
                        break

                # Issues
                if not results["forms"]:
                    results["issues"].append("No forms found on page")

                if not results["ctas"]:
                    results["issues"].append("No clear CTAs found")

                if not results["contact_info"]:
                    results["issues"].append("No visible contact information")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing conversion elements: {str(e)}"

        @tool
        def analyze_trust_signals(html: str) -> str:
            """Analyze trust signals, testimonials, and credibility indicators.

            Args:
                html: HTML content to analyze

            Returns:
                Trust signal analysis
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "testimonials": [],
                    "client_logos": False,
                    "certifications": [],
                    "social_proof": [],
                    "security_indicators": [],
                    "issues": [],
                    "trust_score_factors": []
                }

                text_content = soup.get_text().lower()

                # Look for testimonial sections
                testimonial_keywords = ['testimonial', 'review', 'what our', 'customer says', 'client says']
                for section in soup.find_all(['section', 'div']):
                    section_id = section.get('id', '').lower()
                    section_class = ' '.join(section.get('class', [])).lower()
                    if any(kw in section_id or kw in section_class for kw in testimonial_keywords):
                        results["testimonials"].append({
                            "element": section.name,
                            "id": section.get('id')
                        })
                        results["trust_score_factors"].append("Testimonial section found")

                # Look for client logos
                logo_keywords = ['client', 'partner', 'trusted by', 'logo', 'brand']
                for section in soup.find_all(['section', 'div']):
                    section_class = ' '.join(section.get('class', [])).lower()
                    if any(kw in section_class for kw in logo_keywords):
                        img_count = len(section.find_all('img'))
                        if img_count >= 3:
                            results["client_logos"] = True
                            results["trust_score_factors"].append(f"Client logos section ({img_count} logos)")
                            break

                # Look for certification mentions
                cert_keywords = ['certified', 'certification', 'iso', 'soc 2', 'gdpr', 'hipaa', 'pci', 'compliant']
                for kw in cert_keywords:
                    if kw in text_content:
                        results["certifications"].append(kw.upper())
                        results["trust_score_factors"].append(f"{kw.upper()} mentioned")

                # Social proof indicators
                social_proof_patterns = [
                    r'(\d+[,\d]*)\+?\s*(customer|user|client|compan)',
                    r'trusted by\s*(\d+[,\d]*)',
                    r'(\d+[,\d]*)\s*review'
                ]
                for pattern in social_proof_patterns:
                    matches = re.findall(pattern, text_content, re.IGNORECASE)
                    if matches:
                        results["social_proof"].append(str(matches[0]))

                # Security indicators
                security_keywords = ['secure', 'ssl', 'encrypted', 'privacy', 'gdpr']
                for kw in security_keywords:
                    if kw in text_content:
                        results["security_indicators"].append(kw)

                # Issues
                if not results["testimonials"]:
                    results["issues"].append("No testimonial section found")

                if not results["client_logos"]:
                    results["issues"].append("No client logo section found")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing trust signals: {str(e)}"

        @tool
        def analyze_content_structure(html: str) -> str:
            """Analyze content structure for AI readability and extraction.

            Args:
                html: HTML content to analyze

            Returns:
                Content structure analysis for AEO
            """
            try:
                soup = BeautifulSoup(html, 'lxml')
                results = {
                    "word_count": 0,
                    "paragraph_count": 0,
                    "avg_paragraph_length": 0,
                    "list_count": 0,
                    "table_count": 0,
                    "image_count": 0,
                    "images_with_alt": 0,
                    "internal_links": 0,
                    "external_links": 0,
                    "content_sections": [],
                    "readability_factors": [],
                    "issues": []
                }

                # Word count
                text = soup.get_text()
                words = text.split()
                results["word_count"] = len(words)

                # Paragraphs
                paragraphs = soup.find_all('p')
                results["paragraph_count"] = len(paragraphs)
                if paragraphs:
                    total_p_words = sum(len(p.get_text().split()) for p in paragraphs)
                    results["avg_paragraph_length"] = round(total_p_words / len(paragraphs))

                # Lists
                results["list_count"] = len(soup.find_all(['ul', 'ol']))

                # Tables
                results["table_count"] = len(soup.find_all('table'))

                # Images
                images = soup.find_all('img')
                results["image_count"] = len(images)
                results["images_with_alt"] = len([img for img in images if img.get('alt')])

                # Links
                links = soup.find_all('a', href=True)
                for link in links:
                    href = link.get('href', '')
                    if href.startswith('http') and 'example.com' not in href:  # External
                        results["external_links"] += 1
                    elif href.startswith('/') or href.startswith('#'):  # Internal
                        results["internal_links"] += 1

                # Content sections (by semantic elements)
                for section in soup.find_all(['article', 'section', 'main', 'aside']):
                    heading = section.find(['h1', 'h2', 'h3'])
                    results["content_sections"].append({
                        "type": section.name,
                        "heading": heading.get_text(strip=True)[:50] if heading else None
                    })

                # Readability factors
                if results["word_count"] > 300:
                    results["readability_factors"].append("Sufficient content depth")
                else:
                    results["issues"].append("Thin content (< 300 words)")

                if results["list_count"] > 0:
                    results["readability_factors"].append("Uses bullet/numbered lists")

                if results["avg_paragraph_length"] < 100:
                    results["readability_factors"].append("Good paragraph chunking")
                elif results["avg_paragraph_length"] > 200:
                    results["issues"].append("Paragraphs too long for easy reading")

                if results["images_with_alt"] == results["image_count"] and results["image_count"] > 0:
                    results["readability_factors"].append("All images have alt text")
                elif results["image_count"] > 0 and results["images_with_alt"] < results["image_count"]:
                    results["issues"].append(f"Missing alt text on {results['image_count'] - results['images_with_alt']} image(s)")

                return json.dumps(results, indent=2)

            except Exception as e:
                return f"Error analyzing content structure: {str(e)}"

        return [
            fetch_page_html,
            analyze_meta_tags,
            analyze_headings,
            analyze_schema_markup,
            analyze_faq_patterns,
            analyze_conversion_elements,
            analyze_trust_signals,
            analyze_content_structure
        ]

    def _create_agent(self):
        """Create a ReAct agent using LangGraph's create_react_agent"""

        system_prompt = """You are an expert Digital Presence analyst evaluating websites for SEO, AEO (Answer Engine Optimization), and CRO (Conversion Rate Optimization).

Your goal is to comprehensively analyze a website across 8 dimensions:

SEO Dimensions:
1. Technical SEO - Meta tags, canonicals, structure
2. Content Quality - Depth, relevance, value
3. On-Page SEO - Headings, internal links, images

AEO Dimensions (Answer Engine Optimization - how well AI can extract content):
4. Structured Data - Schema.org/JSON-LD markup
5. AI Content Readability - Clear definitions, good chunking
6. FAQ Optimization - Q&A patterns for AI extraction

CRO Dimensions:
7. Conversion Elements - CTAs, forms, user journey
8. Trust Signals - Testimonials, certifications, social proof

ANALYSIS METHODOLOGY:
1. First, fetch the page HTML using fetch_page_html
2. Then use ALL analysis tools to gather comprehensive data:
   - analyze_meta_tags for SEO metadata
   - analyze_headings for content structure
   - analyze_schema_markup for AEO structured data
   - analyze_faq_patterns for AEO Q&A optimization
   - analyze_conversion_elements for CRO
   - analyze_trust_signals for CRO trust factors
   - analyze_content_structure for overall readability

3. Synthesize findings into a comprehensive report

OUTPUT FORMAT:
After gathering all data, provide structured analysis for each dimension with:
- Key findings
- Strengths identified
- Issues/gaps found
- Specific recommendations

Be thorough - use ALL tools to build a complete picture of the website's digital presence."""

        agent = create_react_agent(
            model=self.model,
            tools=self.tools,
            prompt=system_prompt
        )

        return agent

    async def analyze_website(
        self,
        company_name: str,
        website_url: str,
        industry: Optional[str] = None,
        progress_callback=None
    ) -> Dict[str, Any]:
        """
        Conduct comprehensive website analysis using the LangGraph ReAct agent

        Args:
            company_name: Company name
            website_url: Website URL to analyze
            industry: Optional industry
            progress_callback: Optional callback(type, message, detail) for progress events
        """

        # Tool descriptions for progress reporting
        tool_descriptions = {
            "fetch_page_html": ("Fetching page HTML", f"Downloading {website_url}"),
            "analyze_meta_tags": ("Analyzing meta tags", "Extracting SEO metadata"),
            "analyze_headings": ("Analyzing headings", "Checking H1-H6 hierarchy"),
            "analyze_schema_markup": ("Analyzing schema markup", "Checking JSON-LD structured data"),
            "analyze_faq_patterns": ("Analyzing FAQ patterns", "Detecting Q&A content"),
            "analyze_conversion_elements": ("Analyzing conversions", "Finding CTAs and forms"),
            "analyze_trust_signals": ("Analyzing trust signals", "Checking testimonials, badges"),
            "analyze_content_structure": ("Analyzing content", "Evaluating readability")
        }

        if progress_callback:
            progress_callback("info", "Loading Claude model", "claude-opus-4-5-20251101")

        analysis_request = f"""Analyze the digital presence of: {company_name}
Website: {website_url}
"""
        if industry:
            analysis_request += f"Industry: {industry}\n"

        analysis_request += """
Please conduct a thorough analysis:
1. Fetch the homepage HTML
2. Analyze all SEO factors (meta tags, headings, content structure)
3. Analyze all AEO factors (structured data, FAQ patterns, AI readability)
4. Analyze all CRO factors (conversion elements, trust signals)

After gathering all data, provide a comprehensive assessment of the website's digital presence maturity."""

        config = {
            "configurable": {"thread_id": f"analysis-{company_name}"},
            "recursion_limit": 50  # Allow more tool calls for comprehensive analysis
        }

        if progress_callback:
            progress_callback("info", "Sending analysis request", "Agent starting")

        # Use stream to get intermediate results
        tool_calls_made = 0
        final_response = "No response generated"

        for chunk in self.agent.stream(
            {"messages": [HumanMessage(content=analysis_request)]},
            config=config,
            stream_mode="updates"
        ):
            # Check for tool calls in the chunk
            if "agent" in chunk:
                agent_messages = chunk["agent"].get("messages", [])
                for msg in agent_messages:
                    if hasattr(msg, 'tool_calls') and msg.tool_calls:
                        for tool_call in msg.tool_calls:
                            tool_name = tool_call.get("name", "unknown")
                            tool_calls_made += 1
                            if progress_callback:
                                desc = tool_descriptions.get(tool_name, (tool_name, "Processing"))
                                progress_callback("tool", desc[0], desc[1])

            # Check for tool results
            if "tools" in chunk:
                tool_messages = chunk["tools"].get("messages", [])
                for msg in tool_messages:
                    if hasattr(msg, 'name'):
                        if progress_callback:
                            progress_callback("tool_done", f"Completed: {msg.name}", None)

            # Get final response from last agent message
            if "agent" in chunk:
                agent_messages = chunk["agent"].get("messages", [])
                for msg in agent_messages:
                    if hasattr(msg, 'content') and msg.content and not hasattr(msg, 'tool_calls'):
                        final_response = msg.content

        if progress_callback:
            progress_callback("info", "Analysis complete", f"{tool_calls_made} tools executed")

        # Handle case where final_response is a list
        if isinstance(final_response, list):
            final_response = final_response[0].get("text", str(final_response)) if final_response else "No response"

        return {
            "company_name": company_name,
            "website_url": website_url,
            "industry": industry,
            "analysis_findings": final_response,
            "analysis_summary": final_response[:2000] if isinstance(final_response, str) else str(final_response)[:2000],
            "tool_calls_made": tool_calls_made
        }

    def generate_dimension_prompt(
        self,
        analysis_findings: str,
        dimension: DigitalPresenceDimension
    ) -> str:
        """Generate a prompt for scoring a specific dimension based on analysis findings"""

        dimension_def = DIGITAL_PRESENCE_FRAMEWORK[dimension]

        prompt = f"""Based on the website analysis findings below, assess the maturity level for: {dimension_def.name}
Category: {dimension_def.category}
Description: {dimension_def.description}

Maturity Levels:
"""

        for level in MaturityLevel:
            criteria = dimension_def.levels[level]
            prompt += f"\n{level.value.upper()} ({criteria.score_range[0]}-{criteria.score_range[1]}): {criteria.description}\n"
            prompt += "Characteristics:\n"
            for char in criteria.characteristics:
                prompt += f"  - {char}\n"

        prompt += f"\nAnalysis Findings:\n{analysis_findings}\n\n"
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


def create_page_analysis_agent(anthropic_api_key: str) -> PageAnalysisAgent:
    """Factory function to create a page analysis agent"""
    return PageAnalysisAgent(anthropic_api_key)
