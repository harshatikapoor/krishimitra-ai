# KrishiMitra AI — AI-powered smart farming assistant

## Problem
Many farmers cannot quickly get reliable, understandable advice when a crop or soil problem appears. Experts are far away, and information is rarely in their own language.

## Solution
A mobile-friendly web app where a farmer uploads photos (soil, leaf/crop, farm), asks questions by text or voice, and gets structured, honest guidance in Gujarati, Hindi or English. The AI separates **what it can see**, **what it suspects**, and **what needs a lab test or expert**. It never invents pesticide doses.

## Tech stack
Python, Django 5, SQLite (PostgreSQL-ready), HTML/CSS/JS, Bootstrap 5, Google Gemini API (`google-genai` SDK), Open-Meteo (weather, free), Pillow, WhiteNoise.

## Features
Registration/login · profile · dashboard · language switch (gu/hi/en) · photo analysis (soil, crop, environment; up to 3 photos) with structured JSON validated by the server · chatbot with memory (last 10 messages) and follow-ups on past reports · voice (browser speech) · weather + rule-based alerts + optional AI tips · history with crop filter (oldest→newest) · delete records/account · expert resources page.

## Architecture
```
Browser ──► Django views ──► SQLite (users, profiles, analyses, chats)
               │  ├─► analysis/ai.py ──► Gemini API (images + chat + tips)
               │  └─► weather/views.py ──► Open-Meteo API
               └─► media/uploads (resized JPEGs, served only to their owner)
```
Apps: `accounts` (user + Profile), `analysis` (ImageAnalysis, AnalysisImage, all Gemini code in `ai.py`), `chatbot` (Conversation, ChatMessage), `weather`.
Language handling: Gemini is asked to write the whole answer directly in the farmer's language (JSON keys stay English). Only one answer is stored per analysis.

## Setup
See **INSTALLATION_GUIDE.md**. API key goes only in `.env` (copy from `.env.example`).

## Costs
Gemini API usage may be limited or billed depending on your Google AI Studio plan (separate from any Google AI Pro subscription). Each photo check = 1 call; each chat message = 1 call; weather tips = 1 call only when clicked. Photos are shrunk to 1280 px first. Hosting and persistent image storage may cost money on deployment. Open-Meteo is free for non-commercial use (check its terms).

## Hackathon demo (5 minutes)
1. Landing page: state the problem (30 s).
2. Register as a farmer, language Gujarati (30 s).
3. Dashboard → Check crop/leaf → upload 1–2 real leaf photos, crop "cotton" → show the loading screen and the report. Point out the yellow notice and "Evidence and limits" (1.5 min).
4. Switch language to Hindi on dashboard, analyse another photo (30 s).
5. "Ask a follow-up question" → chat; try the microphone in Chrome (1 min).
6. Weather page → "Use my location" → AI tips (30 s).
7. History → filter by crop → delete a record; mention privacy (30 s).
Tip: do a full dry run beforehand with your own key and real photos, and keep a screenshot backup in case Wi-Fi fails.

## Screenshots
_Add your own screenshots here after running the app (`docs/` folder)._

## Testing status
Automated tests (`python manage.py test`) cover register/login, validation, private access, missing-key errors, with Gemini stubbed **only inside tests**. **Not tested by the author:** live Gemini responses, Gujarati/Hindi output quality, voice on real devices, live Open-Meteo calls, deployment. Test these yourself before the demo (checklist in INSTALLATION_GUIDE.md, Step 5).

## Not implemented (future work)
Separate Farm/Recommendation/WeatherRecord/Notification tables and scheduled reminders (alerts are computed on the weather page), side-by-side photo comparison, translated UI labels (UI chrome is English; AI answers use the chosen language), Gemini-based voice (browser speech is used instead), SMS/WhatsApp, more languages.
"# krishimitra-ai" 
