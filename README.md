# Eidra - AI Readiness Assessment Platform

A comprehensive platform for assessing organizational AI maturity, powered by Deep Agents and Claude Sonnet 4.5.

## Overview

Eidra evaluates companies across 8 critical dimensions of AI readiness:

1. **Data Infrastructure & Quality**: Data systems, quality, and accessibility
2. **AI Strategy & Vision**: Strategic alignment and executive buy-in
3. **Talent & Skills**: AI capabilities and upskilling programs
4. **AI Use Cases & Applications**: Deployment breadth and impact
5. **AI Governance & Risk Management**: Policies and controls
6. **AI Ethics & Responsibility**: Ethical practices and fairness
7. **ROI Measurement & Value Realization**: Business value tracking
8. **Technology Stack & Infrastructure**: ML platforms and MLOps

Each dimension is scored on a 5-level maturity scale:
- **Initial (0-20)**: Ad-hoc, unstructured
- **Developing (21-40)**: Emerging capabilities
- **Defined (41-60)**: Documented and standardized
- **Managed (61-80)**: Proactive and optimized
- **Optimizing (81-100)**: Industry-leading innovation

## Architecture

### Backend (Python)
- **Deep Agents**: Autonomous research agents for company analysis
- **FastAPI**: Modern async API framework
- **Tavily**: Web search capabilities
- **Claude Sonnet 4.5**: LLM for analysis and scoring

### Frontend (Next.js)
- **Next.js 15**: React framework with App Router
- **Tailwind CSS**: Utility-first styling
- **RadixUI**: Accessible component library
- **Real-time polling**: Status updates during assessment

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- API Keys:
  - Anthropic API key (for Claude)
  - Tavily API key (for web search)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API keys

# Run server
python -m app.main
```

Backend will be available at http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local

# Run development server
npm run dev
```

Frontend will be available at http://localhost:3000

## Usage

1. **Start Assessment**: Enter company name, website (optional), and industry
2. **Wait for Analysis**: Deep agents research the company (2-3 minutes)
3. **Review Results**: View comprehensive assessment with scores and recommendations
4. **Explore Details**: Click "View Detailed Analysis" to see dimension breakdowns
5. **Export/Share**: Download PDF or schedule consultation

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

## Features

### Backend
- ✅ Deep Agent research system with web search
- ✅ 8-dimension maturity framework
- ✅ 5-level scoring system
- ✅ Industry-specific customization
- ✅ Automated evidence gathering
- ✅ Consulting opportunity identification

### Frontend
- ✅ Clean, professional UI
- ✅ Real-time progress tracking
- ✅ Interactive result visualizations
- ✅ Artifact panel for detailed analysis
- ✅ Responsive design
- ✅ Loading states and spinners

## Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Code Structure

**Backend:**
```
backend/
├── app/
│   ├── agents/           # Deep Agent implementations
│   ├── api/              # FastAPI routes
│   ├── config/           # Settings and configuration
│   ├── models/           # Data models and framework
│   ├── services/         # Business logic
│   └── main.py           # Application entry point
├── requirements.txt
└── .env.example
```

**Frontend:**
```
frontend/
├── src/
│   ├── app/              # Next.js pages
│   ├── components/       # React components
│   └── lib/              # Utilities and API client
├── package.json
└── tailwind.config.ts
```

## Customization

### Adding New Dimensions
1. Update `backend/app/models/maturity_framework.py`
2. Add dimension definition with criteria
3. Update frontend dimension labels

### Customizing Industry Templates
Edit `INDUSTRY_TEMPLATES` in `maturity_framework.py`

### UI Theming
Modify colors in `frontend/src/app/globals.css` and `tailwind.config.ts`

## Deployment

### Backend (Production)
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend (Production)
```bash
npm run build
npm start
```

## Future Enhancements

- [ ] PDF report generation
- [ ] Email notifications
- [ ] Multi-language support
- [ ] Benchmark comparisons
- [ ] Historical trend tracking
- [ ] Custom report templates
- [ ] Integration with CRM systems

## License

Proprietary - All rights reserved

## Support

For questions or support, please contact the development team.

---

**Powered by:**
- Deep Agents (LangChain/LangGraph)
- Claude Sonnet 4.5 by Anthropic
- Next.js & Tailwind CSS
