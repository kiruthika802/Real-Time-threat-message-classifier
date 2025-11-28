from flask import Flask, request, jsonify
import joblib, os, re, requests
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
NOTIFY_CHAT = os.getenv('FLASK_NOTIFY_CHAT_ID')

app = Flask(__name__)
MODEL_PATH = 'models/call_classifier.pkl'
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None

def notify_telegram(text):
    if not BOT_TOKEN or not NOTIFY_CHAT:
        return
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    try:
        requests.post(url, data={'chat_id': NOTIFY_CHAT, 'text': text})
    except Exception as e:
        print('notify failed', e)

@app.route('/report_call', methods=['POST'])
def report_call():
    data = request.json or {}
    phone = data.get('phone','')
    duration = data.get('duration',0)
    r = re.sub(r'\D','', phone)
    if not r or model is None:
        return jsonify({'status':'no_model_or_phone'}), 400
    prefix = int(r[:3]) if len(r)>=3 else 0
    last4 = int(r[-4:]) if len(r)>=4 else 0
    pred = model.predict([[prefix,last4]])[0]
    text = f'Incoming call: {phone} — {pred.upper()} (duration={duration})'
    notify_telegram(text)
    return jsonify({'status':'ok','pred':pred})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
