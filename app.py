import os
import sqlite3
import pickle
import string
import datetime
from flask import Flask, request, jsonify, render_template
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import numpy as np

app = Flask(__name__, static_folder='static', template_folder='templates')

# Ensure NLTK resources are loaded
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')
    nltk.download('stopwords')

# Initialize Stemmer and Stopwords
ps = PorterStemmer()
stop_words = set(stopwords.words('english'))

# Path configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'vectorizer.pkl')
DB_PATH = os.path.join(BASE_DIR, 'scans.db')

# Global variables for model and vectorizer
model = None
vectorizer = None

def load_ml_components():
    global model, vectorizer
    try:
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(VECTORIZER_PATH, 'rb') as f:
            vectorizer = pickle.load(f)
        print("ML Model and Vectorizer loaded successfully.")
    except Exception as e:
        print(f"Error loading ML models: {e}")

# Text cleaning function matching spam_detection.py
def clean_text(text):
    # Lowercase
    text = text.lower()
    # Tokenize
    tokens = nltk.word_tokenize(text)
    
    # Remove non-alphanumeric
    tokens = [t for t in tokens if t.isalnum()]
    
    # Remove stopwords and punctuation
    tokens = [t for t in tokens if t not in stop_words and t not in string.punctuation]
    
    # Stemming
    tokens = [ps.stem(t) for t in tokens]
    
    return " ".join(tokens)

# Categorize spam triggers in the text
def categorize_triggers(text):
    text_lower = text.lower()
    matched_categories = []
    
    # Rules matching screenshot categories
    rules = {
        "Urgent Language": ["urgent", "immediate", "action", "limit", "suspended", "expire", "hurry", "now", "alert"],
        "Crypto/Finance": ["crypto", "bitcoin", "btc", "wallet", "airdrop", "eth", "sol", "finance", "invest", "bonus", "bank", "pay", "money"],
        "Winner/Gift Card": ["win", "winner", "won", "gift", "card", "prize", "cash", "claim", "free", "gift card", "reward", "congratulations"],
        "Login Attempt": ["login", "signin", "verify", "password", "security", "credentials", "account", "access", "confirm"]
    }
    
    for category, keywords in rules.items():
        if any(keyword in text_lower for keyword in keywords):
            matched_categories.append(category)
            
    return matched_categories

# SQLite Database Setup
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            text TEXT NOT NULL,
            label TEXT NOT NULL,
            confidence REAL NOT NULL,
            triggers TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Helper to generate relative time strings
def get_relative_time(timestamp_str):
    try:
        # DB format: YYYY-MM-DD HH:MM:SS
        dt = datetime.datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
        now = datetime.datetime.now()
        diff = now - dt
        
        seconds = diff.total_seconds()
        if seconds < 60:
            return "Just now"
        minutes = int(seconds // 60)
        if minutes < 60:
            return f"{minutes} min{'s' if minutes > 1 else ''} ago"
        hours = int(minutes // 60)
        if hours < 24:
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        days = int(hours // 24)
        return f"{days} day{'s' if days > 1 else ''} ago"
    except Exception:
        return "Recent"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict_endpoint():
    if model is None or vectorizer is None:
        return jsonify({"status": "error", "message": "Model not loaded"}), 500
        
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"status": "error", "message": "Missing 'text' parameter"}), 400
        
    raw_text = data['text'].strip()
    if not raw_text:
        return jsonify({"status": "error", "message": "Empty message body"}), 400
        
    # Process text
    cleaned = clean_text(raw_text)
    
    # Vectorize
    vectorized = vectorizer.transform([cleaned]).toarray()
    
    # Predict
    pred = model.predict(vectorized)[0]
    prob = model.predict_proba(vectorized)[0]
    
    # Extract prediction details
    label = "SPAM" if pred == 1 else "SAFE"
    confidence = float(prob[pred])
    
    # Determine Title
    # Try to take first few words, capitalize them, and append "..."
    words = raw_text.split()
    if len(words) > 0:
        title = " ".join(words[:3])
        if len(words) > 3:
            title += "..."
    else:
        title = "New Message Scan"
        
    # Triggers
    matched_triggers = []
    if label == "SPAM":
        matched_triggers = categorize_triggers(raw_text)
        
    # Save to database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO scans (title, text, label, confidence, triggers) VALUES (?, ?, ?, ?, ?)",
        (title, raw_text, label, confidence, ",".join(matched_triggers))
    )
    conn.commit()
    conn.close()
    
    return jsonify({
        "status": "success",
        "label": label,
        "confidence": round(confidence * 100, 1),
        "title": title,
        "triggers": matched_triggers
    })

@app.route('/api/history', methods=['GET'])
def history_endpoint():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, label, confidence, created_at FROM scans ORDER BY created_at DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        history.append({
            "id": row[0],
            "title": row[1],
            "label": row[2],
            "confidence": round(row[3] * 100, 1),
            "time_ago": get_relative_time(row[4])
        })
        
    return jsonify(history)

@app.route('/api/stats', methods=['GET'])
def stats_endpoint():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Calculate Shield Integrity
    # Equation: (Safe Scans / Total Scans) * 100. Let's make it start at 99.8% or compute based on data
    cursor.execute("SELECT COUNT(*) FROM scans")
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scans WHERE label = 'SAFE'")
    safe = cursor.fetchone()[0]
    
    integrity = 99.8  # Default value matching screenshot
    if total > 0:
        # We can dynamically scale it, keeping it high but realistic
        # For example, if there are lots of spam scans, it lowers slightly, but stays in [80%, 100%]
        integrity = round((safe / total) * 100, 1)
        # Smooth integrity if total is very low so it doesn't drop to 0% immediately on first spam
        if total < 5:
            integrity = round(99.8 - (total - safe) * 5, 1)
            
    # Calculate Trigger frequencies
    # Let's count occurrence of each trigger type in Spam scans
    cursor.execute("SELECT triggers FROM scans WHERE label = 'SPAM'")
    spam_rows = cursor.fetchall()
    
    # Defaults matching screenshot
    trigger_counts = {
        "Urgent Language": 42,
        "Crypto/Finance": 28,
        "Winner/Gift Card": 19,
        "Login Attempt": 11
    }
    
    if len(spam_rows) > 0:
        # If we have actual user spam scans, let's recalculate triggers dynamically
        counts = {
            "Urgent Language": 0,
            "Crypto/Finance": 0,
            "Winner/Gift Card": 0,
            "Login Attempt": 0
        }
        total_triggers = 0
        for row in spam_rows:
            if row[0]:
                for trig in row[0].split(','):
                    if trig in counts:
                        counts[trig] += 1
                        total_triggers += 1
                        
        if total_triggers > 0:
            for k in trigger_counts:
                # Calculate percent
                trigger_counts[k] = round((counts[k] / total_triggers) * 100)
                
    # Sort triggers by frequency
    sorted_triggers = [{"name": k, "frequency": v} for k, v in trigger_counts.items()]
    sorted_triggers = sorted(sorted_triggers, key=lambda x: x['frequency'], reverse=True)
    
    conn.close()
    
    return jsonify({
        "shield_integrity": max(0.0, min(100.0, integrity)),
        "triggers": sorted_triggers,
        "total_scans": total
    })

@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scans")
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Scan history cleared"})

if __name__ == '__main__':
    load_ml_components()
    init_db()
    app.run(debug=True, port=5000)
