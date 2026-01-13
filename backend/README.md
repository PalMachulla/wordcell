# AI Readiness Assessment - Backend

Python backend powered by Deep Agents for conducting comprehensive AI readiness assessments.

## Setup

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

4. **Run the server:**
```bash
python -m app.main
# Or use uvicorn directly:
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

### Start Assessment
```bash
POST /api/assessments
{
  "company_name": "Acme Corp",
  "company_website": "https://acme.com",
  "industry": "retail"
}
```

### Check Status
```bash
GET /api/assessments/{assessment_id}/status
```

### Get Results
```bash
GET /api/assessments/{assessment_id}
```

### List Assessments
```bash
GET /api/assessments
```

## Architecture

- **Deep Agents**: Research agents that gather company information
- **Maturity Framework**: 8-dimension, 5-level assessment model
- **FastAPI**: Modern async API framework
- **Pydantic**: Data validation and settings management

## Assessment Dimensions

1. Data Infrastructure & Quality
2. AI Strategy & Vision
3. Talent & Skills
4. AI Use Cases & Applications
5. AI Governance & Risk Management
6. AI Ethics & Responsibility
7. ROI Measurement & Value Realization
8. Technology Stack & Infrastructure

## Maturity Levels

- **Initial (0-20)**: Ad-hoc, unstructured
- **Developing (21-40)**: Emerging capabilities
- **Defined (41-60)**: Documented and standardized
- **Managed (61-80)**: Proactive and optimized
- **Optimizing (81-100)**: Industry-leading innovation
