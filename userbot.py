from telethon import TelegramClient, events
import os, joblib
API_ID = int(os.getenv('TEL_API_ID','0'))
API_HASH = os.getenv('TEL_API_HASH','')
SESSION = 'teleshield_user.session'
client = TelegramClient(SESSION, API_ID, API_HASH)
model_path = 'models/spam_classifier.pkl'
vec_path = 'models/vectorizer.pkl'
spam_model = joblib.load(model_path) if os.path.exists(model_path) else None
vectorizer = joblib.load(vec_path) if os.path.exists(vec_path) else None
@client.on(events.NewMessage(incoming=True))
async def handler(event):
    if event.is_private:
        text = event.raw_text or ''
        if vectorizer and spam_model:
            v = vectorizer.transform([text])
            pred = spam_model.predict(v)[0]
            if pred == 'spam':
                await event.reply('Automated detection: This message looks like spam.')
if __name__ == '__main__':
    client.start()
    client.run_until_disconnected()
