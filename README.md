# KhetSathi (ক্ষেতসাথী)

**A Bengali-speaking personal farm assistant** — built for **Studio1 Buildathon (PS-04 · Agriculture)**.

KhetSathi helps farmers track their fields and receive **one clear, timed next step** in Bengali. It remembers crop history, previous problems, and cyclone damage in a dedicated, consent-based Geniffy memory space per farmer so every follow-up uses the farmer's own records.

## Key Features

- **Simple Mobile-First Bengali UI**: Six large buttons (`কথা বলুন`, `আমার জমি`, `ফসলের সমস্যা`, `আবহাওয়া`, `জমির ইতিহাস`, `আমার তথ্য`) with Bengali speech recognition (`bn-IN`), Bengali text-to-speech, and a lightweight text fallback.
- **Consent-Based Per-Farmer Memory (Geniffy)**: Server-side `GeniffyClient` keeps API keys off the client, retrieves a briefing before generating advice, saves confirmed farmer updates, and lets farmers view or delete their memory at any time.
- **Safe, Timed Advice**: Avoids guessing pesticide treatments for uncertain crop problems (e.g., paddy leaf spots) and refers farmers to an agricultural extension worker.
- **Cyclone & Weather Safety**: Displays official weather/cyclone warnings with links to IMD guidance, reminds farmers of flood-prone plots, and never encourages field visits during unsafe weather.

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate  # On Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` in your browser.

## Three-Minute Demo (Ratan)

1. Click **১. রতনের জমি সেট করুন** to register Ratan's paddy field.
2. In **কথা বলুন**, enter or speak: `আমার ধানের পাতায় বাদামি দাগ দেখা যাচ্ছে। কী করব?`
3. Open **জমির ইতিহাস** to view the retrieved Geniffy briefing and answer the follow-up (`কমেছে` / `বেড়েছে`).
4. Toggle **ঘূর্ণিঝড় সতর্কতা** to see official cyclone warnings and safe-weather advice.

## Running Tests

```bash
pytest
```
