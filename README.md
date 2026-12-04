# 🔍 InsightIQ — Intelligent Market Research Assistant

> An AI-powered market research dashboard built with HTML/CSS/JS + Node.js (Express) + Google Gemini API.

![HTML](https://img.shields.io/badge/HTML-87%25-orange)
![CSS](https://img.shields.io/badge/CSS-10%25-blue)
![JavaScript](https://img.shields.io/badge/JavaScript-1.5%25-yellow)

---

## ✨ Features

- 🤖 **AI Search** — Ask any market research question, powered by Google Gemini
- 📈 **Market Trends** — Live trend tracking across 24,810+ sources
- 🏢 **Competitor Intelligence** — SWOT analysis, market share, threat scoring
- 💬 **Sentiment Analysis** — NLP across 450K+ mentions (news, Reddit, LinkedIn, X)
- 📊 **Analytics** — Query history, source breakdown, monthly usage charts
- 🗓️ **Scheduled Scans** — Automate research at set intervals
- ⚙️ **Settings** — Save profile, AI preferences, and notification toggles (persisted via localStorage)

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/pranavnrpt/Intelligent-Market-Research-Assistant.git
cd Intelligent-Market-Research-Assistant
```

### 2. Create your `.env` file
```bash
cp .env.example .env
```
Open `.env` and replace `your_gemini_api_key_here` with your key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### 3. Install dependencies
```bash
npm install
```

### 4. Start the backend server
```bash
npm start
```
You should see:
```
✅  InsightIQ backend running at http://localhost:3001
   Open: http://localhost:3001/index.html
```

### 5. Open the app
Navigate to **http://localhost:3001/index.html** in your browser.

---

## 📁 Project Structure

```
├── server.js              # Express backend — proxies Gemini API calls
├── .env                   # Your secret API key (gitignored)
├── .env.example           # Safe template to share
├── package.json           # Node dependencies
├── shared.css             # Shared stylesheet for all pages
├── index.html             # Dashboard
├── ai-search.html         # Full AI Search page (live Gemini answers)
├── market-trends.html     # Market Trends tracker
├── competitor-intel.html  # Competitor Intelligence + SWOT
├── sentiment.html         # Sentiment Analysis
├── my-reports.html        # Saved reports
├── analytics.html         # Usage analytics
├── scheduled-scans.html   # Automated scan scheduler
└── settings.html          # User settings (saved to localStorage)
```

---

## 🔐 Security

- The Gemini API key is stored in `.env` and never committed to git
- `.gitignore` excludes `.env`, `node_modules/`, and OS files
- The Express backend proxies all AI calls so the key is never exposed to the browser

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JS |
| Backend | Node.js, Express |
| AI | Google Gemini 2.0 Flash (`@google/genai`) |
| Storage | Browser localStorage (settings) |

---

*Built by [pranavnrpt](https://github.com/pranavnrpt)*
