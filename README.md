# 🔍 InsightIQ — Intelligent Market Research Assistant

> An AI-powered market research dashboard built with HTML/CSS/JS + Python Flask + Google Gemini API.

![HTML](https://img.shields.io/badge/HTML-87%25-orange)
![CSS](https://img.shields.io/badge/CSS-10%25-blue)
![Python](https://img.shields.io/badge/Python-Flask-blue)

---

## ✨ Features

- 🤖 **AI Search** — Ask any market research question, powered by Google Gemini
- 📈 **Market Trends** — Live trend tracking across 24,810+ sources
- 🏢 **Competitor Intelligence** — SWOT analysis, market share, threat scoring
- 💬 **Sentiment Analysis** — NLP across 450K+ mentions (news, Reddit, LinkedIn, X)
- 📊 **Analytics** — Query history, source breakdown, monthly usage charts
- 🗓️ **Scheduled Scans** — Automate research at set intervals
- ⚙️ **Settings** — Save profile, AI preferences, and notification toggles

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

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Start the Flask backend
```bash
python app.py
```
You should see:
```
✅  InsightIQ Flask backend running at http://localhost:5000
   Open: http://localhost:5000/index.html
```

### 5. Open the app
Navigate to **http://localhost:5000/index.html** in your browser.

---

## 📁 Project Structure

```
├── app.py                 # Flask backend — proxies Gemini API calls
├── requirements.txt       # Python dependencies
├── .env                   # Your secret API key (gitignored)
├── .env.example           # Safe template to share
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
- The Flask backend proxies all AI calls so the key is never exposed to the browser

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JS |
| Backend | Python 3, Flask, Flask-CORS |
| AI | Google Gemini 2.5 Flash (`google-genai`) |
| Storage | Browser localStorage (settings) |

---

*Built by [pranavnrpt](https://github.com/pranavnrpt)*
