# WordCell / Eidra Black Label - Ralph Refactoring Prompt

## Project Overview

**Project**: WordCell - AI Maturity & Digital Presence Assessment Suite
**Internal Name**: Eidra Black Label
**Objective**: Refactor monolithic local app into cloud-native split architecture

### Current State (What Exists)
- **Backend**: FastAPI + LangGraph + SQLite (local)
- **Frontend**: Next.js 15 + Tailwind (single page app)
- **Assessment Types**: AI Maturity (8 dimensions) + Digital Presence/AEO (8 dimensions)
- **Agents**: BrandResearchAgent (Tavily search) + PageAnalysisAgent (HTML parsing)
- **Auth**: None
- **Database**: SQLite with JSON serialization

### Target Architecture
```
Frontend (Vercel)          Backend (Cloud Run)         Data Layer
├── Next.js 15 + Tailwind  ├── FastAPI                 ├── Supabase Postgres
├── Supabase Auth UI       ├── LangGraph               ├── Supabase Auth
├── Assessment forms       ├── Firecrawl integration   └── JWT verification
└── Results dashboard      └── Scoring logic
```

---

## CRITICAL: Design Preservation Requirements

The refactor MUST preserve the existing dark terminal aesthetic exactly. Do NOT redesign.

### Design Inventory (MUST MATCH)

**Color Palette:**
```css
/* Primary Colors */
--bg-primary: #0a0a0a     /* Near black - main background */
--bg-secondary: #141414   /* Dark gray - card backgrounds */
--bg-card: #1a1a1a        /* Slightly lighter - borders/dividers */

/* Accent Color */
--accent: #10b981         /* Terminal green - primary action color */
--accent-hover: #059669   /* Darker green - hover states */

/* Text Colors */
--text-primary: #e5e5e5   /* Off-white - primary text */
--text-secondary: #a3a3a3 /* Gray - secondary text */
--text-muted: #525252     /* Dark gray - timestamps, placeholders */

/* Status Colors */
--info: #10b981           /* Green */
--warning: #f59e0b        /* Amber */
--error: #ef4444          /* Red */
--link: #3b82f6           /* Blue */
```

**Typography:**
```css
font-family: 'JetBrains Mono', 'SF Mono', 'Fira Code', 'Consolas', monospace;
font-size: 12px;          /* Log entries */
line-height: 1.6;         /* Log entries */
```

**Spacing & Borders:**
```css
--radius: 0.25rem;        /* Minimal border radius */
border-color: #1a1a1a;    /* Subtle borders */
scrollbar-width: 4px;     /* Minimal scrollbar */
```

**Custom CSS Classes to Preserve:**
- `.cursor-blink::after` - Terminal cursor animation
- `.shimmer-text` - Loading state animation (green gradient)
- `.spinner` - 12px green spinner
- `.score-bar` / `.score-bar-fill` - Progress bars
- `.log-entry`, `.log-timestamp`, `.log-info`, `.log-warning`, `.log-error`
- `.terminal-block` - Code/output blocks
- `.btn-primary` - Green buttons with black text

---

## Phase 1: Foundation (Supabase + Auth Setup)

### Objective
Set up Supabase project with database schema and Google OAuth restricted to company domains.

### Tasks

#### 1.1 Supabase Project Setup
1. Create new Supabase project (or use existing)
2. Note down: Project URL, Anon Key, Service Role Key
3. Create `.env.supabase` file with credentials (gitignored)

#### 1.2 Database Schema Migration
Convert SQLite schema to PostgreSQL:

```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Assessments table
CREATE TABLE assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    company_name TEXT NOT NULL,
    company_website TEXT,
    industry TEXT,
    assessment_type TEXT NOT NULL CHECK (assessment_type IN ('ai_readiness', 'digital_presence')),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'researching', 'analyzing', 'completed', 'error')),
    overall_score DECIMAL(5,2),
    overall_maturity_level TEXT CHECK (overall_maturity_level IN ('initial', 'developing', 'defined', 'managed', 'optimizing')),
    dimension_scores JSONB,
    research_summary TEXT,
    recommendations JSONB,
    consulting_opportunities JSONB,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for user queries
CREATE INDEX idx_assessments_user_id ON assessments(user_id);
CREATE INDEX idx_assessments_created_at ON assessments(created_at DESC);

-- Row Level Security
ALTER TABLE assessments ENABLE ROW LEVEL SECURITY;

-- Users can only see their own assessments
CREATE POLICY "Users can view own assessments" ON assessments
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own assessments" ON assessments
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own assessments" ON assessments
    FOR UPDATE USING (auth.uid() = user_id);

-- Updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER assessments_updated_at
    BEFORE UPDATE ON assessments
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();
```

#### 1.3 Google OAuth Configuration

**In Google Cloud Console:**
1. Create OAuth 2.0 Client ID (Web application)
2. Add authorized redirect URI: `https://<project-ref>.supabase.co/auth/v1/callback`
3. Note Client ID and Client Secret

**In Supabase Dashboard:**
1. Go to Authentication > Providers > Google
2. Enable Google provider
3. Enter Client ID and Client Secret
4. Set "Authorized Client IDs" (optional)

#### 1.4 Domain Restriction Implementation

**Backend verification function** (critical security layer):
```python
# backend/app/auth/domain_restriction.py
ALLOWED_DOMAINS = ["curamando.com", "eidra.no"]

def verify_user_domain(email: str) -> bool:
    """Verify email domain is in allowed list."""
    if not email or "@" not in email:
        return False
    domain = email.split("@")[1].lower()
    return domain in ALLOWED_DOMAINS

def get_domain_restriction_error() -> str:
    return f"Access restricted to company domains: {', '.join(ALLOWED_DOMAINS)}"
```

**Frontend OAuth call with domain hint:**
```typescript
const { data, error } = await supabase.auth.signInWithOAuth({
  provider: 'google',
  options: {
    queryParams: {
      hd: 'curamando.com',  // Hints to Google to show only this domain
    },
    redirectTo: `${window.location.origin}/auth/callback`
  }
});
```

### Deliverables
- [ ] Supabase project with PostgreSQL schema
- [ ] Google OAuth configured in Supabase dashboard
- [ ] Domain restriction code implemented
- [ ] Environment variables documented
- [ ] Local connection test passing

### Success Criteria
- Can connect to Supabase from local machine
- Google OAuth login works
- Non-company emails are rejected at backend level
- Schema matches SQLite data model

---

## **HARD STOP 1: Verify Supabase Connection**

Before proceeding to Phase 2:
1. Test database connection from local Python
2. Test Google OAuth login flow
3. Verify domain restriction rejects personal Gmail
4. Confirm RLS policies work

**Verification commands:**
```bash
# Test Supabase connection
python -c "from supabase import create_client; client = create_client('URL', 'KEY'); print(client.table('assessments').select('*').limit(1).execute())"
```

Output: `HARD STOP 1 COMPLETE` when verified.

---

## Phase 2: Backend Split (FastAPI + Cloud Run)

### Objective
Extract backend logic into standalone FastAPI application deployable to Cloud Run.

### Tasks

#### 2.1 Project Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry
│   ├── config.py                  # Pydantic settings
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── jwt_verification.py    # Supabase JWT verification
│   │   └── domain_restriction.py  # Company domain check
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py              # All endpoints
│   │   └── dependencies.py        # Auth dependencies
│   ├── db/
│   │   ├── __init__.py
│   │   └── supabase_client.py     # Supabase client singleton
│   ├── models/
│   │   ├── __init__.py
│   │   ├── maturity_framework.py  # (existing)
│   │   └── digital_presence_framework.py  # (existing)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── assessment_service.py  # (existing, modify DB calls)
│   │   └── digital_presence_service.py  # (existing, modify DB calls)
│   └── agents/
│       ├── __init__.py
│       ├── brand_research_agent.py  # (existing)
│       └── page_analysis_agent.py   # (existing)
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_endpoints.py
│   └── conftest.py
├── Dockerfile
├── requirements.txt
├── .env.example
└── cloudbuild.yaml
```

#### 2.2 JWT Verification Middleware

```python
# backend/app/auth/jwt_verification.py
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from app.config import settings
from app.auth.domain_restriction import verify_user_domain

security = HTTPBearer()

async def verify_jwt(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    """Verify Supabase JWT and domain restriction."""
    token = credentials.credentials

    try:
        # Decode without verification first to get claims
        # In production, verify with Supabase JWT secret
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated"
        )

        email = payload.get("email")
        if not email:
            raise HTTPException(status_code=401, detail="No email in token")

        if not verify_user_domain(email):
            raise HTTPException(
                status_code=403,
                detail=f"Access restricted to company domains"
            )

        return {
            "user_id": payload.get("sub"),
            "email": email,
            "role": payload.get("role")
        }

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")
```

#### 2.3 API Endpoints with Auth

```python
# backend/app/api/routes.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from app.auth.jwt_verification import verify_jwt
from app.services.assessment_service import AssessmentService
from app.services.digital_presence_service import DigitalPresenceService

router = APIRouter(prefix="/api")

@router.post("/assessments")
async def start_assessment(
    request: StartAssessmentRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(verify_jwt)
):
    """Start a new assessment (requires auth)."""
    # User ID from JWT for RLS
    assessment_id = await service.start_assessment(
        company_name=request.company_name,
        company_website=request.company_website,
        industry=request.industry,
        assessment_type=request.assessment_type,
        user_id=user["user_id"]
    )
    return {"assessment_id": assessment_id}

@router.get("/assessments")
async def list_assessments(user: dict = Depends(verify_jwt)):
    """List user's assessments (RLS enforced)."""
    return await service.list_assessments(user_id=user["user_id"])

@router.get("/assessments/{assessment_id}")
async def get_assessment(
    assessment_id: str,
    user: dict = Depends(verify_jwt)
):
    """Get specific assessment (RLS enforced)."""
    return await service.get_assessment(assessment_id, user_id=user["user_id"])

# SSE streaming endpoint
@router.get("/assessments/{assessment_id}/stream")
async def stream_progress(
    assessment_id: str,
    user: dict = Depends(verify_jwt)
):
    """Stream assessment progress via SSE."""
    # ... existing SSE logic
```

#### 2.4 Supabase Client

```python
# backend/app/db/supabase_client.py
from supabase import create_client, Client
from app.config import settings

_client: Client | None = None

def get_supabase_client() -> Client:
    """Get Supabase client singleton."""
    global _client
    if _client is None:
        _client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY  # Service role for backend
        )
    return _client
```

#### 2.5 Service Layer Updates

Update `assessment_service.py` and `digital_presence_service.py`:
- Replace SQLite calls with Supabase client
- Add `user_id` parameter to all operations
- Use JSONB instead of JSON serialization

#### 2.6 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ app/

# Environment
ENV PORT=8080
ENV PYTHONUNBUFFERED=1

# Run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

#### 2.7 Cloud Run Deployment Config

```yaml
# cloudbuild.yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/wordcell-backend', '.']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/wordcell-backend']
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - 'run'
      - 'deploy'
      - 'wordcell-backend'
      - '--image'
      - 'gcr.io/$PROJECT_ID/wordcell-backend'
      - '--region'
      - 'europe-north1'
      - '--platform'
      - 'managed'
      - '--allow-unauthenticated'
```

### Deliverables
- [ ] FastAPI app with all endpoints
- [ ] JWT verification middleware
- [ ] Domain restriction enforcement
- [ ] Supabase client integration
- [ ] Dockerfile that builds successfully
- [ ] All tests passing

### Success Criteria
- `uvicorn app.main:app --reload` runs locally
- All 8 endpoints respond correctly
- JWT verification rejects invalid tokens
- Domain restriction rejects non-company emails
- Dockerfile builds without errors
- Tests pass: `pytest tests/`

---

## **HARD STOP 2: Verify Backend API**

Before proceeding to Phase 3:
1. Start backend locally
2. Test all endpoints with valid JWT
3. Verify domain restriction works
4. Run full test suite

**Verification:**
```bash
# Run tests
pytest tests/ -v

# Manual endpoint test
curl -H "Authorization: Bearer <valid-jwt>" http://localhost:8000/api/assessments
```

Output: `HARD STOP 2 COMPLETE` when verified.

---

## Phase 3: Frontend Split (Vercel + Supabase Auth)

### Objective
Refactor frontend for Vercel deployment with Supabase Auth UI, maintaining exact visual design.

### Tasks

#### 3.1 Project Structure
```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx           # Root layout (preserved)
│   │   ├── page.tsx             # Home/landing with auth
│   │   ├── globals.css          # (PRESERVE EXACTLY)
│   │   ├── auth/
│   │   │   └── callback/
│   │   │       └── route.ts     # OAuth callback handler
│   │   └── dashboard/
│   │       └── page.tsx         # Main assessment app (protected)
│   ├── components/
│   │   ├── auth/
│   │   │   ├── LoginButton.tsx
│   │   │   ├── LogoutButton.tsx
│   │   │   └── AuthProvider.tsx
│   │   ├── assessment/
│   │   │   ├── AssessmentForm.tsx
│   │   │   ├── AssessmentProgress.tsx
│   │   │   └── AssessmentResults.tsx
│   │   └── ui/                  # (PRESERVE EXACTLY)
│   ├── lib/
│   │   ├── api.ts               # Backend API client with auth
│   │   ├── supabase/
│   │   │   ├── client.ts        # Browser client
│   │   │   └── server.ts        # Server client
│   │   └── utils.ts
│   └── middleware.ts            # Auth middleware
├── tailwind.config.ts           # (PRESERVE EXACTLY)
├── next.config.ts
└── package.json
```

#### 3.2 Supabase Auth Integration

```typescript
// src/lib/supabase/client.ts
import { createBrowserClient } from '@supabase/ssr'

export function createClient() {
  return createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  )
}
```

```typescript
// src/lib/supabase/server.ts
import { createServerClient } from '@supabase/ssr'
import { cookies } from 'next/headers'

export async function createClient() {
  const cookieStore = await cookies()
  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll()
        },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value, options }) =>
            cookieStore.set(name, value, options)
          )
        },
      },
    }
  )
}
```

#### 3.3 Auth Middleware

```typescript
// src/middleware.ts
import { createServerClient } from '@supabase/ssr'
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

const ALLOWED_DOMAINS = ['curamando.com', 'eidra.no']

export async function middleware(request: NextRequest) {
  let response = NextResponse.next({ request })

  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll()
        },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value)
          )
          response = NextResponse.next({ request })
          cookiesToSet.forEach(({ name, value, options }) =>
            response.cookies.set(name, value, options)
          )
        },
      },
    }
  )

  const { data: { user } } = await supabase.auth.getUser()

  // Protected routes
  if (request.nextUrl.pathname.startsWith('/dashboard')) {
    if (!user) {
      return NextResponse.redirect(new URL('/', request.url))
    }

    // Domain check
    const email = user.email || ''
    const domain = email.split('@')[1]?.toLowerCase()
    if (!ALLOWED_DOMAINS.includes(domain)) {
      await supabase.auth.signOut()
      return NextResponse.redirect(new URL('/?error=domain', request.url))
    }
  }

  return response
}

export const config = {
  matcher: ['/dashboard/:path*']
}
```

#### 3.4 Login Button (Dark Theme Styled)

```typescript
// src/components/auth/LoginButton.tsx
'use client'

import { createClient } from '@/lib/supabase/client'

export function LoginButton() {
  const supabase = createClient()

  const handleLogin = async () => {
    await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: {
        queryParams: {
          hd: 'curamando.com',
        },
        redirectTo: `${window.location.origin}/auth/callback`
      }
    })
  }

  return (
    <button
      onClick={handleLogin}
      className="btn-primary px-6 py-2 text-sm font-medium"
    >
      Sign in with Google
    </button>
  )
}
```

#### 3.5 API Client with Auth Token

```typescript
// src/lib/api.ts
import axios from 'axios'
import { createClient } from '@/lib/supabase/client'

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
})

// Add auth token to all requests
api.interceptors.request.use(async (config) => {
  const supabase = createClient()
  const { data: { session } } = await supabase.auth.getSession()

  if (session?.access_token) {
    config.headers.Authorization = `Bearer ${session.access_token}`
  }

  return config
})

export { api }
```

#### 3.6 OAuth Callback Handler

```typescript
// src/app/auth/callback/route.ts
import { createClient } from '@/lib/supabase/server'
import { NextResponse } from 'next/server'

export async function GET(request: Request) {
  const requestUrl = new URL(request.url)
  const code = requestUrl.searchParams.get('code')

  if (code) {
    const supabase = await createClient()
    await supabase.auth.exchangeCodeForSession(code)
  }

  return NextResponse.redirect(new URL('/dashboard', requestUrl.origin))
}
```

#### 3.7 Environment Variables for Vercel

```
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
NEXT_PUBLIC_API_URL=https://wordcell-backend-xxx.run.app
```

### CRITICAL: Design Preservation Checklist

- [ ] `globals.css` - Copy EXACTLY from current codebase
- [ ] `tailwind.config.ts` - Copy EXACTLY from current codebase
- [ ] JetBrains Mono font loading preserved
- [ ] All custom CSS classes preserved (.cursor-blink, .shimmer-text, .spinner, etc.)
- [ ] Dark color scheme (#0a0a0a, #141414, #10b981) unchanged
- [ ] Terminal-style log entries unchanged
- [ ] Score bars and progress indicators unchanged
- [ ] Button styles unchanged

### Deliverables
- [ ] Next.js app with Supabase Auth
- [ ] Google OAuth login flow working
- [ ] Protected /dashboard route
- [ ] API client with auth tokens
- [ ] All styling preserved exactly
- [ ] Vercel deployment config

### Success Criteria
- `npm run dev` runs locally
- Google OAuth login works
- Non-company emails rejected
- Assessment CRUD works through authenticated API
- Visual diff: looks identical to original
- `npm run build` succeeds

---

## **HARD STOP 3: Verify Frontend Authentication**

Before proceeding to Phase 4:
1. Test Google OAuth login flow
2. Verify domain restriction rejects personal Gmail
3. Test assessment creation through backend API
4. Visual comparison with original design

**Verification:**
```bash
# Build check
npm run build

# Visual verification
# Take screenshots and compare with original
```

Output: `HARD STOP 3 COMPLETE` when verified.

---

## Phase 4: Firecrawl Integration

### Objective
Replace custom PageAnalysisAgent HTML fetching with Firecrawl API for robust web scraping.

### Tasks

#### 4.1 Install Firecrawl SDK

```bash
pip install firecrawl-py
```

Add to `requirements.txt`:
```
firecrawl-py>=1.0.0
```

#### 4.2 Firecrawl Configuration

```python
# backend/app/config.py
class Settings(BaseSettings):
    # ... existing settings
    FIRECRAWL_API_KEY: str = ""

    model_config = SettingsConfigDict(env_file=".env")
```

#### 4.3 Firecrawl Service

```python
# backend/app/services/firecrawl_service.py
from firecrawl import FirecrawlApp
from app.config import settings

class FirecrawlService:
    def __init__(self):
        self.app = FirecrawlApp(api_key=settings.FIRECRAWL_API_KEY)

    async def scrape_url(self, url: str) -> dict:
        """Scrape a URL using Firecrawl."""
        try:
            result = self.app.scrape_url(
                url,
                params={
                    'formats': ['markdown', 'html'],
                    'onlyMainContent': True
                }
            )
            return {
                'success': True,
                'markdown': result.get('markdown', ''),
                'html': result.get('html', ''),
                'metadata': result.get('metadata', {})
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'markdown': '',
                'html': ''
            }

    async def crawl_site(self, url: str, limit: int = 10) -> list:
        """Crawl multiple pages from a site."""
        try:
            result = self.app.crawl_url(
                url,
                params={
                    'limit': limit,
                    'scrapeOptions': {
                        'formats': ['markdown']
                    }
                },
                poll_interval=5
            )
            return result.get('data', [])
        except Exception as e:
            return []

_service: FirecrawlService | None = None

def get_firecrawl_service() -> FirecrawlService:
    global _service
    if _service is None:
        _service = FirecrawlService()
    return _service
```

#### 4.4 Update PageAnalysisAgent

```python
# backend/app/agents/page_analysis_agent.py
from app.services.firecrawl_service import get_firecrawl_service

class PageAnalysisAgent:
    def __init__(self):
        self.firecrawl = get_firecrawl_service()

    async def analyze_website(self, url: str) -> dict:
        """Analyze website using Firecrawl for content extraction."""
        # Use Firecrawl instead of direct HTTP requests
        result = await self.firecrawl.scrape_url(url)

        if not result['success']:
            return {
                'success': False,
                'error': f"Failed to scrape URL: {result.get('error', 'Unknown error')}"
            }

        # Parse the HTML for structured data analysis
        html = result['html']
        markdown = result['markdown']
        metadata = result['metadata']

        # Existing analysis logic on the extracted content
        analysis = {
            'html_content': html,
            'markdown_content': markdown,
            'meta_tags': self._extract_meta_tags(html),
            'structured_data': self._extract_structured_data(html),
            'headings': self._extract_headings(html),
            'title': metadata.get('title', ''),
            'description': metadata.get('description', ''),
            # ... rest of analysis
        }

        return {
            'success': True,
            'analysis': analysis
        }
```

#### 4.5 Error Handling for Crawl Failures

```python
# Enhanced error handling in digital_presence_service.py
async def run_assessment(self, assessment_id: str) -> None:
    try:
        # ... existing logic

        # Website analysis with Firecrawl
        analysis_result = await self.page_agent.analyze_website(website_url)

        if not analysis_result['success']:
            error_msg = analysis_result.get('error', 'Unknown crawl error')

            # Check for specific error types
            if 'captcha' in error_msg.lower():
                error_msg = "Website has captcha protection. Manual analysis may be required."
            elif 'blocked' in error_msg.lower():
                error_msg = "Website blocked automated access. Try again later."
            elif 'timeout' in error_msg.lower():
                error_msg = "Website took too long to respond."

            await self._update_assessment_error(assessment_id, error_msg)
            return

        # Continue with dimension analysis...

    except Exception as e:
        await self._update_assessment_error(assessment_id, str(e))
```

### Deliverables
- [ ] Firecrawl SDK integrated
- [ ] PageAnalysisAgent updated to use Firecrawl
- [ ] Error handling for captcha/blocked sites
- [ ] Fallback messaging for crawl failures
- [ ] Tests for Firecrawl integration

### Success Criteria
- Digital Presence assessment completes with Firecrawl
- Captcha-protected sites return helpful error message
- Blocked sites don't crash the assessment
- Results stored in Supabase

---

## Post-Refactor Verification

### Full System Test
1. Start backend: `uvicorn app.main:app --port 8000`
2. Start frontend: `npm run dev`
3. Login with Google (company email)
4. Create AI Readiness assessment - verify completion
5. Create Digital Presence assessment - verify completion
6. View assessment history
7. Logout and verify protected routes redirect

### Deployment Checklist
- [ ] Backend deployed to Cloud Run
- [ ] Frontend deployed to Vercel
- [ ] Environment variables set in both platforms
- [ ] Custom domain configured (optional)
- [ ] CORS configured for production URLs

---

## Stuck Handling

If stuck at any phase:

1. **Database connection issues**: Check Supabase URL and keys, verify network access
2. **OAuth not working**: Verify Google Cloud Console config, check redirect URIs
3. **Domain restriction failing**: Check email extraction from JWT, verify domain list
4. **Firecrawl errors**: Check API key, verify URL format, check rate limits
5. **Build failures**: Check for TypeScript errors, verify all imports

**Escalation**: If stuck for more than 3 iterations on the same issue, output detailed error and request human intervention.

---

## Suggested Ralph Command

```bash
/ralph:ralph-loop "$(cat wordcell-ralph-prompt.md)" --max-iterations 50 --completion-promise "COMPLETE"
```

For individual phases:
- Phase 1 (Foundation): `--max-iterations 15`
- Phase 2 (Backend): `--max-iterations 20`
- Phase 3 (Frontend): `--max-iterations 20`
- Phase 4 (Firecrawl): `--max-iterations 10`

---

## Out of Scope

Do NOT implement during this refactor:
- New assessment types
- UI redesign or new components
- Color scheme changes
- Multi-tenancy / team features
- Payment integration
- Advanced analytics
- New frameworks or libraries beyond specified

Focus ONLY on the split architecture refactor while preserving exact functionality and design.
