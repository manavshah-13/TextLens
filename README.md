# TextLens
<img width="1918" height="1027" alt="image" src="https://github.com/user-attachments/assets/20d591cd-a183-4594-b0d4-e9e9d4c2d9bd" />

> **Smart Text Classification Engine**

TextLens is a Machine Learning-powered Email and SMS Classification system that analyzes text messages and predicts whether they are **Spam** or **Safe (Ham)** in real time. Built using Flask, Scikit-Learn, NLP techniques, and TF-IDF vectorization, TextLens delivers highly accurate classifications with a lightweight and efficient architecture.

---

## 🚀 Features

* 📩 Email & SMS Spam Detection
* 🤖 Machine Learning Powered Classification
* 🧠 NLP-based Text Processing
* ⚡ Real-Time Prediction
* 📊 Confidence Score Display
* 📝 Recent Scan History
* 🎨 Clean and Responsive User Interface

---

## 🛠️ Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript

### Backend

* Flask (Python)

### Machine Learning

* Scikit-Learn
* Natural Language Processing (NLP)

### Vectorization

* TF-IDF Vectorizer (`max_features=3000`)

### Classification Model

* Multinomial Naive Bayes

---

## 📂 Project Structure

```text
TextLens/
│
├── static/
│   ├── css/
│   ├── js/
│   └── assets/
│
├── templates/
│   └── index.html
│
├── model/
│   ├── vectorizer.pkl
│   └── model.pkl
│
├── app.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Machine Learning Workflow

```text
Input Message
      │
      ▼
Text Preprocessing
      │
      ▼
TF-IDF Vectorization
(max_features = 3000)
      │
      ▼
Multinomial Naive Bayes
      │
      ▼
Spam / Safe Prediction
      │
      ▼
Confidence Score Output
```

---

## 📊 Model Performance

| Metric     | Score                   |
| ---------- | ----------------------- |
| Accuracy   | 97.10%                  |
| Precision  | 100%                    |
| Model      | Multinomial Naive Bayes |
| Vectorizer | TF-IDF (3000 Features)  |

### Why Multinomial Naive Bayes?

After evaluating multiple algorithms, Multinomial Naive Bayes provided the best balance of:

* High Accuracy
* Fast Training Time
* Efficient Text Classification
* Low Computational Cost

---

## 🖼️ Application Preview

### TextLens Dashboard

The dashboard allows users to enter Email or SMS content and instantly receive classification results with confidence scores.

```text
Prediction Example:
Message:
"URGENT: Win a $1000 Gift Card! Claim your reward now..."

Result: SPAM
Confidence: 94.5%
```

> Replace this section with uploaded screenshots inside the repository:

```markdown
![Dashboard](screenshots/dashboard.png)
```

---

## 🔧 Installation

### Clone the Repository

```bash
git clone https://github.com/yourusername/TextLens.git
cd TextLens
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## 💡 Usage

1. Launch the Flask application.
2. Enter an Email or SMS message.
3. Click **Scan for Spam**.
4. View:

   * Prediction Result
   * Confidence Score
   * Recent Scan History

---

## 🎯 Future Enhancements

* User Authentication
* Message Analytics Dashboard
* Deep Learning Models (LSTM/BERT)
* Email Integration
* Bulk Message Scanning
* Cloud Deployment
* REST API Support

---

## 👨‍💻 Author

**Manav Shah**

Machine Learning & Full Stack Development Enthusiast

---

## ⭐ Support

If you found this project useful, consider giving it a star on GitHub.

---

### TextLens

**Smart Text Classification Engine**
