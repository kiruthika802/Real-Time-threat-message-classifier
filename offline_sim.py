# Simple offline simulator to test spam detection without Telegram
import argparse, joblib, os, csv
from utils.context_analyzer import is_money_confirmation, contains_spam_pattern
def load_models():
    if os.path.exists('models/vectorizer.pkl') and os.path.exists('models/spam_classifier.pkl'):
        vec = joblib.load('models/vectorizer.pkl')
        model = joblib.load('models/spam_classifier.pkl')
        return vec, model
    return None, None
def classify_text(vec, model, text):
    if is_money_confirmation(text):
        return 'ham', 0.99
    if vec is None or model is None:
        return 'unknown', 0.0
    v = vec.transform([text])
    p = model.predict_proba(v)[0]
    labels = model.classes_
    idx = p.argmax()
    return labels[idx], float(p[idx])
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', help='CSV file with text column to test', default=None)
    args = parser.parse_args()
    vec, model = load_models()
    if args.file:
        import pandas as pd
        df = pd.read_csv(args.file)
        for i,row in df.iterrows():
            label, conf = classify_text(vec, model, row['text'])
            print(f'{row["text"][:80]}... => {label} ({conf:.2f})')
    else:
        while True:
            t = input('Enter message (or quit): ')
            if t.lower() in ('quit','exit'): break
            label, conf = classify_text(vec, model, t)
            print(f'Label: {label}, Confidence: {conf:.2f}')
