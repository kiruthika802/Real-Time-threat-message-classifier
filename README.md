Teleshield v3 — Full Feature Pack (All Features)
------------------------------------------------
This package contains an advanced Teleshield project with:
- Massive datasets (500+ messages, 500+ call/contact samples)
- LLM-like intent analysis scaffold (offline simulation)
- Private & Group spam detection, stealth/public modes
- Streamlit dashboard, Flask call receiver, Telethon userbot scaffold
- Voice & image detection scaffolds (STT/OCR hooks)
- PDF report generator, trust evolution, auto-retrain scaffold
- Attractive console UI and offline simulation mode

Usage:
1. Extract to a folder (e.g., E:\Teleshield_v3)
2. Create and activate venv, then install requirements:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
3. Copy .env.example -> .env and set BOT_TOKEN, ADMIN_ID, and optional keys
4. Train models:
   python train_ml.py
5. Run bot:
   python bot.py
6. Run dashboard (optional):
   streamlit run dashboard/app.py
7. Run call_receiver (if using Android forwarder):
   python call_receiver.py
8. Offline simulation mode:
   python offline_sim.py --help
