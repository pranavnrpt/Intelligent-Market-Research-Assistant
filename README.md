# InsightIQ — Setup Instructions

## 1. Create your .env file
Copy `.env.example` to `.env` and paste your Gemini API key:

```
cp .env.example .env
```

Then open `.env` and replace `your_gemini_api_key_here` with your actual key.

## 2. Install dependencies
```
npm install
```

## 3. Start the backend server
```
npm start
```
You should see:
  ✅  InsightIQ backend running at http://localhost:3001
  Open: http://localhost:3001/index.html

## 4. Open the app
Open your browser and go to:
  http://localhost:3001/index.html

The sidebar navigation, AI Search bar, and all pages will work.
Type any market research question and click "Ask AI" — it calls Gemini and shows the answer live.

## Project structure
  server.js          — Express backend (never expose this port publicly)
  .env               — Your secret API key (never commit this to git)
  .env.example       — Safe template to share
  package.json       — Dependencies
  index.html         — Dashboard
  ai-search.html     — Full AI Search page
  market-trends.html — Market Trends
  competitor-intel.html — Competitor Intelligence
  sentiment.html     — Sentiment Analysis
  my-reports.html    — My Reports
  analytics.html     — Analytics
  scheduled-scans.html — Scheduled Scans
  settings.html      — Settings
  shared.css         — Shared styles
