from flask import Flask, request, jsonify
import pickle
import os
from flask_cors import CORS

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'model_multi.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'vectorizer_multi.pkl')

# Load model and vectorizer
with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

with open(VECTORIZER_PATH, 'rb') as f:
    tfidf = pickle.load(f)

# Optional: NLTK preprocessing
import nltk
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
import string

nltk.download('punkt')
nltk.download('stopwords')

ps = PorterStemmer()

def transform_text(text):
    text = text.lower()
    text = nltk.word_tokenize(text)
    y = [i for i in text if i.isalnum()]
    y = [i for i in y if i not in stopwords.words('english') and i not in string.punctuation]
    y = [ps.stem(i) for i in y]
    return " ".join(y)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        text = data.get('text', '')
        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # Preprocess
        transformed_text = transform_text(text)
        vector_input = tfidf.transform([transformed_text])

        # Predict
        prediction = model.predict(vector_input)[0]
        prediction_probs = model.predict_proba(vector_input)[0]

        # Map classes to probabilities
        classes = model.classes_.tolist()  # e.g., ['Spam', 'Promotions', 'Social', 'Phishing', 'Personal']
        prob_dict = {c: round(float(p), 4) for c, p in zip(classes, prediction_probs)}

        return jsonify({
            'prediction': prediction,
            'probabilities': prob_dict
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
