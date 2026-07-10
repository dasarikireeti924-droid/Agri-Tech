# 🌱 AI Irrigation Planner

A responsive web application that generates AI-powered 7-day irrigation schedules using **IBM watsonx.ai Granite 3.3-8B-Instruct**.

---

## Features

- **AI-powered recommendations** – Granite 3.3 LLM produces structured irrigation plans
- **Farm-aware inputs** – crop type, soil, area, season, rainfall, irrigation method
- **Structured 5-section output** – Farm Summary, Water Requirements, 7-Day Schedule, Watering Tips, Warnings
- **Responsive UI** – works on desktop, tablet, and mobile
- **Copy to clipboard** – one-click copy of the generated schedule
- **Zero SDK dependencies** – calls watsonx.ai REST API directly via `requests`

---

## Tech Stack

| Layer     | Technology                                  |
|-----------|---------------------------------------------|
| Backend   | Python 3.10+ · Flask 3.x                    |
| AI        | IBM watsonx.ai · Granite 3.3-8B-Instruct    |
| Auth      | IBM Cloud IAM (API key → Bearer token)      |
| Frontend  | Vanilla HTML5 / CSS3 / JavaScript           |

---

## Project Structure

```
irrigation_planner/
├── app.py                  # Flask app + watsonx.ai REST integration
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Main responsive UI
└── static/
    ├── css/
    │   └── style.css       # Responsive styles
    └── js/
        └── app.js          # Frontend logic
```

---

## Setup & Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure credentials

Credentials are pre-configured in `app.py`. To override, set environment variables:

```bash
set WATSONX_API_KEY=<your-api-key>
set WATSONX_PROJECT_ID=<your-project-id>
set WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### 3. Start the server

```bash
python app.py
```

### 4. Open in browser

```
http://localhost:5000
```

---

## How It Works

1. User fills in farm details (crop, soil, area, season, location, irrigation method)
2. Flask backend builds a structured Granite chat prompt
3. App exchanges the IBM Cloud API key for an IAM Bearer token (cached for ~1 hour)
4. Sends a generation request to `POST /ml/v1/text/generation`
5. Formatted response rendered in the browser with markdown-like styling

---

## watsonx.ai Configuration

| Parameter        | Value                                    |
|------------------|------------------------------------------|
| Model            | `ibm-granite/granite-3.3-8b-instruct`   |
| Endpoint         | `https://us-south.ml.cloud.ibm.com`      |
| Max new tokens   | 1200                                     |
| Temperature      | 0.3 (deterministic, factual output)      |
| Top-p            | 0.9                                      |
| Repetition penalty | 1.1                                    |
