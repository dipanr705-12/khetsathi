# KhetSathi (ক্ষেতসাথী)

**A Bengali-speaking personal farm assistant** — built for **Studio1 Buildathon (PS-04 · Agriculture)**.

🌐 **Live Web App:** [https://dipanr705-12.github.io/khetsathi/](https://dipanr705-12.github.io/khetsathi/)
📄 **Complete Project PDF:** [KhetSathi_Project_Documentation.pdf](KhetSathi_Project_Documentation.pdf) (21 pages — architecture, 12 languages, 36 states/UTs India map, API reference, and source code)

KhetSathi helps farmers track their fields and receive **one clear, timed next step** in Bengali. It remembers crop history, previous problems, and cyclone damage in a dedicated, consent-based Geniffy memory space per farmer so every follow-up uses the farmer's own records.

> **How the live link works:** The GitHub Pages deployment serves the mobile-friendly Bengali web app ([static/index.html](static/index.html)) using an in-browser memory engine (`localStorage`) so anyone can try the full 3-minute demo immediately without running a server. When run with the Python FastAPI backend below, the same UI automatically connects to `/api/*` and server-side Geniffy memory.

## Key Features

- **Whole India Map Plot Selection**: Interactive **Leaflet + OpenStreetMap** map covering all of India (with a quick-jump dropdown for all **28 states & 8 union territories**, GPS **Use My Location**, draggable plot pin, saved-plot markers colored by flood risk, and stored latitude/longitude coordinates).
- **12 Language Options**: Switch seamlessly between **বাংলা (Bengali)**, **English**, **हिन्दी (Hindi)**, **অসমীয়া (Assamese)**, **ଓଡ଼ିଆ (Odia)**, **தமிழ் (Tamil)**, **తెలుగు (Telugu)**, **मराठी (Marathi)**, **ગુજરાતી (Gujarati)**, **ಕನ್ನಡ (Kannada)**, **മലയാളം (Malayalam)**, and **ਪੰਜਾਬੀ (Punjabi)** — including voice input/playback locale switching.
- **Simple Mobile-First UI**: Six large buttons (`কথা বলুন`, `আমার জমি`, `ফসলের সমস্যা`, `আবহাওয়া`, `জমির ইতিহাস`, `আমার তথ্য`) with speech recognition, text-to-speech, sample prompts, and a lightweight text fallback.
- **Consent-Based Per-Farmer Memory (Geniffy)**: Server-side `GeniffyClient` keeps API keys off the client, retrieves a briefing before generating advice, saves confirmed farmer updates, and lets farmers view or delete their memory at any time.
- **Safe, Timed Advice**: Avoids guessing pesticide treatments for uncertain crop problems (e.g., paddy leaf spots) and refers farmers to an agricultural extension worker.
- **Cyclone & Weather Safety**: Displays official weather/cyclone warnings with links to IMD guidance, reminds farmers of flood-prone plots, and never encourages field visits during unsafe weather.

## Three-Minute Demo (Ratan)

1. Open [https://dipanr705-12.github.io/khetsathi/](https://dipanr705-12.github.io/khetsathi/).
2. Click **১. রতনের জমি সেট করুন** to register Ratan's paddy field (`উত্তর পাড়ার ধান জমি`).
3. In **কথা বলুন**, tap the sample prompt or speak: `আমার ধানের পাতায় বাদামি দাগ দেখা যাচ্ছে। কী করব?`
4. Open **জমির ইতিহাস** to view the retrieved Geniffy briefing and answer the follow-up (`কমেছে` / `বেড়েছে` / `একই আছে`).
5. Toggle **ঘূর্ণিঝড় সতর্কতা** to see official cyclone warnings, flood-prone plot reminders, and safe-weather advice.

## Running the Full FastAPI Backend Locally

```bash
python -m venv .venv
.venv\Scripts\activate  # On Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` in your browser. The frontend detects `/api/health` and switches to the FastAPI server automatically.

## Deploying the FastAPI Backend (Optional)

A [`render.yaml`](render.yaml) blueprint is included for deploying the Python FastAPI backend (`uvicorn app.main:app --host 0.0.0.0 --port $PORT`) on [Render](https://render.com) with your server-side `GENIFFY_API_KEY`.

## Running Tests

```bash
pytest
```
