# WordCell Refactoring Brief for Claude Code

## Instructions
Paste this into Claude Code in your WordCell project folder. Claude Code will read your codebase and generate a phased Ralph prompt.

---

## Project Context

**Project**: WordCell - AI Maturity & Digital Presence Assessment Suite  
**Internal Name**: Eidra Black Label  
**Client**: Eidra / Curamando  
**Owner**: Pål (Director of Innovation)

### Branding & Design Requirements:
- **Project branding**: "Eidra Black Label" - premium, professional positioning
- **Theme**: Dark theme throughout (preserve existing dark styling)
- **Styling**: Keep current visual design - do NOT redesign during refactor
- **Consistency**: Frontend refactor must maintain exact same look and feel
- Claude Code should analyze existing CSS/Tailwind classes and replicate them

### What it does now:
1. **AI Maturity Assessment** - evaluates organizational AI readiness
2. **Digital Presence / AEO Assessment** - scrapes websites to assess readiness for generative search engines (Answer Engine Optimization)

### Current state:
- Everything runs locally
- SQLite database
- No authentication
- Custom crawler that fails on captchas/cookie popups
- Single codebase (not split FE/BE)

### Target architecture:
```
Frontend (Vercel)          Backend (Cloud Run)         Data Layer
├── Next.js + Tailwind     ├── FastAPI                 ├── Supabase Postgres
├── Supabase Auth UI       ├── LangGraph               ├── Supabase Auth
├── Assessment forms       ├── Firecrawl integration   └── (JWT verification)
└── Results dashboard      └── Scoring logic
```

---

## Task for Claude Code

### Step 0: Codebase Analysis
First, read through the current codebase and understand:
- Current file structure
- How the two assessment services work
- Current SQLite schema
- What's frontend vs backend logic currently
- **Design inventory**: Extract existing dark theme colors, fonts, spacing
  - Document Tailwind config / CSS variables
  - Screenshot or note key UI patterns
  - This becomes the style guide for the refactor

### Step 1: GitHub Setup (if not done)
- Initialize git repo if not exists
- Create .gitignore (node_modules, .env, __pycache__, etc.)
- Initial commit of current state
- Help connect to GitHub remote

### Step 2: Generate Ralph Prompt
Create a phased Ralph prompt for the refactoring work:

**Phase 1: Foundation**
- Supabase project setup instructions
- Database schema design (migrate from SQLite)
- Google OAuth configuration in Supabase
- Domain restriction setup (curamando.com, eidra.no, etc.)
- Google Cloud Console OAuth credentials setup
- Environment variables setup

**Phase 2: Backend Split**
- Extract backend logic to FastAPI app
- Supabase Postgres connection
- JWT verification middleware
- API endpoints for both assessment types
- Cloud Run Dockerfile + deployment config

**Phase 3: Frontend Split**  
- Refactor frontend for Vercel deployment
- Supabase Auth UI integration (styled to match dark theme)
- API client to call backend
- Environment config for Vercel
- **CRITICAL**: Preserve existing dark theme and styling exactly
- Extract and document color palette, typography, spacing from current code

**Phase 4: Firecrawl Integration**
- Replace custom crawler with Firecrawl API
- Handle the AEO scraping through Firecrawl
- Proper error handling for crawl failures

### Hard Stops (require human verification):
- After Phase 1: Verify Supabase connection works
- After Phase 2: Verify API endpoints respond correctly
- After Phase 3: Verify frontend can authenticate and call backend

---

## Success Criteria

### Phase 1 Complete When:
- [ ] Supabase project created with schema
- [ ] Google OAuth configured with domain restriction
- [ ] .env files documented
- [ ] Can connect to Supabase from local
- [ ] Login rejected for non-company emails

### Phase 2 Complete When:
- [ ] FastAPI app runs locally
- [ ] All endpoints return correct data
- [ ] JWT verification works
- [ ] Dockerfile builds successfully
- [ ] Tests pass

### Phase 3 Complete When:
- [ ] Frontend builds for Vercel
- [ ] Login/logout flow works (Google OAuth, dark themed)
- [ ] Assessments can be created and viewed
- [ ] Calls backend API successfully
- [ ] Dark theme consistent across all pages
- [ ] Visual diff check: looks identical to original

### Phase 4 Complete When:
- [ ] Firecrawl API integrated
- [ ] AEO assessment crawls pages successfully
- [ ] Handles captcha-protected sites
- [ ] Results stored in Supabase

---

## Out of Scope (for this Ralph run)
- New assessment features
- UI redesign (keep existing dark theme exactly)
- Color scheme changes
- New components or layouts
- Multi-tenancy / team features
- Payment integration
- Advanced analytics

---

## Technical Preferences
- Python 3.11+ for backend
- FastAPI (not Flask or Django)
- Next.js 14+ with App Router
- Tailwind CSS
- Supabase client libraries (official)
- Firecrawl Python SDK

## Authentication Requirements

**Google Workspace SSO with domain restriction**

Eidra group companies use Google Workspace. Auth must:
1. Use Google OAuth (not email/password)
2. Restrict to approved company domains only
3. Reject any non-company Gmail/Google accounts

**Allowed domains** (add more as needed):
- curamando.com
- eidra.no
- (other Eidra subsidiary domains - confirm with Pål)

**Implementation in Supabase:**
```javascript
// In Supabase Auth settings:
// 1. Enable Google provider
// 2. Set up Google Cloud OAuth credentials
// 3. Restrict to hosted domain (hd parameter)

// Frontend check (additional safety):
const allowedDomains = ['curamando.com', 'eidra.no'];

const { data, error } = await supabase.auth.signInWithOAuth({
  provider: 'google',
  options: {
    queryParams: {
      hd: 'curamando.com', // Forces Google to show only this domain
    }
  }
});

// Backend verification (must also check):
// Extract email from JWT, verify domain matches allowed list
```

**Backend domain verification (critical):**
```python
ALLOWED_DOMAINS = ["curamando.com", "eidra.no"]

def verify_user_domain(email: str) -> bool:
    domain = email.split("@")[1]
    return domain in ALLOWED_DOMAINS
```

This ensures even if someone bypasses frontend, backend rejects unauthorized domains.

---

## Generate the Ralph Prompt

After analyzing the codebase, generate a Ralph-ready prompt file that:
1. Includes all phases with clear deliverables
2. Has checkpoints with HARD STOP markers
3. Specifies success criteria per phase
4. Includes stuck-handling instructions
5. Suggests appropriate --max-iterations per phase

Save to: `wordcell-ralph-prompt.md`

Suggested command:
```bash
/ralph:ralph-loop "$(cat wordcell-ralph-prompt.md)" --max-iterations 50 --completion-promise "COMPLETE"
```
