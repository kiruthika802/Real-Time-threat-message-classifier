import os, joblib, pandas as pd, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB, GaussianNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

os.makedirs('models', exist_ok=True)
os.makedirs('logs', exist_ok=True)
os.makedirs('datasets', exist_ok=True)

def train_message_model():
    path = 'datasets/chat_keywords.csv'
    if not os.path.exists(path):
        print('Dataset missing:', path)
        return
    df = pd.read_csv(path)
    X = df['text'].astype(str)
    y = df['label'].astype(str)
    vec = TfidfVectorizer(ngram_range=(1,2), max_features=15000)
    Xv = vec.fit_transform(X)
    X_train, X_test, y_train, y_test = train_test_split(Xv, y, test_size=0.2, random_state=42)
    model = MultinomialNB()
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    print('Message model accuracy:', accuracy_score(y_test, preds))
    joblib.dump(vec, 'models/vectorizer.pkl')
    joblib.dump(model, 'models/spam_classifier.pkl')

def train_call_model():
    path = 'datasets/call_dataset.csv'
    if not os.path.exists(path):
        print('Dataset missing:', path)
        return
    df = pd.read_csv(path)
    df['phone_str'] = df['phone_number'].astype(str).str.replace(r"\\D","",regex=True)
    df['prefix'] = df['phone_str'].str[:3].astype(int)
    df['last4'] = df['phone_str'].str[-4:].astype(int)
    X = df[['prefix','last4']].values
    y = df['label'].astype(str)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    model = GaussianNB()
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    print('Call model accuracy:', accuracy_score(y_test, preds))
    joblib.dump(model, 'models/call_classifier.pkl')

if __name__ == '__main__':
    print('Training message model...')
    train_message_model()
    print('Training call model...')
    train_call_model()
    print('Done. Models saved to models/')
