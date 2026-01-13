# Eidra AI Readiness Assessment - Frontend

Modern, sleek Next.js frontend for the AI Readiness Assessment platform.

## Features

- Clean, professional UI with Tailwind CSS
- RadixUI components for accessibility
- Real-time assessment progress tracking
- Interactive artifact panel for detailed analysis
- Responsive design for all devices
- Smooth animations and loading states

## Setup

1. **Install dependencies:**
```bash
npm install
```

2. **Configure environment:**
```bash
cp .env.local.example .env.local
# Edit .env.local if needed
```

3. **Run development server:**
```bash
npm run dev
```

4. **Open browser:**
Navigate to [http://localhost:3000](http://localhost:3000)

## Tech Stack

- **Next.js 15**: React framework with App Router
- **React 19**: Latest React with hooks
- **Tailwind CSS**: Utility-first CSS framework
- **RadixUI**: Accessible component primitives
- **TypeScript**: Type-safe development
- **Axios**: HTTP client for API calls

## Project Structure

```
src/
├── app/                 # Next.js app router pages
│   ├── layout.tsx      # Root layout
│   ├── page.tsx        # Home page
│   └── globals.css     # Global styles
├── components/         # React components
│   ├── ui/            # Reusable UI components
│   ├── AssessmentForm.tsx
│   ├── AssessmentProgress.tsx
│   ├── AssessmentResults.tsx
│   └── ArtifactPanel.tsx
└── lib/               # Utilities
    ├── api.ts        # API client
    └── utils.ts      # Helper functions
```

## Key Components

### AssessmentForm
Initial form for starting a new assessment

### AssessmentProgress
Real-time progress indicator with status updates

### AssessmentResults
Comprehensive results display with scores and recommendations

### ArtifactPanel
Sliding panel for detailed visualizations and analysis

## Building for Production

```bash
npm run build
npm start
```

## Customization

Colors and themes can be customized in:
- `tailwind.config.ts`: Tailwind theme configuration
- `src/app/globals.css`: CSS variables for colors
