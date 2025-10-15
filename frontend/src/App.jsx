import React, { useState } from "react";
import "./App.css";
import bgImage from "./assets/background-img.jpg";

function App() {
  const [inputText, setInputText] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [probabilities, setProbabilities] = useState(null);
  const [loading, setLoading] = useState(false);

  const handlePredict = async () => {
    if (!inputText) return;
    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: inputText }),
      });
      const data = await response.json();
      setPrediction(data.prediction);
      setProbabilities(data.probabilities);
    } catch (err) {
      console.error(err);
      alert("Error connecting to server. Make sure Flask server is running.");
    }
    setLoading(false);
  };

  return (
    <div className="app-container">
      <div className="overlay"></div>
      <div className="content-box">
        <h1 className="heading">📧 Email / SMS Multi-Class Classifier</h1>

        <textarea
          className="text-area"
          rows="6"
          placeholder="Paste your email or SMS text here..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
        />

        <button className="predict-btn" onClick={handlePredict} disabled={loading}>
          {loading ? "Predicting..." : "🔮 Predict"}
        </button>

        {prediction && (
          <div className="result-box">
            <h2 className="result-title">Predicted Class</h2>
            <p className="predicted">{prediction}</p>

            {probabilities && (
              <>
                <h2 className="result-title">Class Probabilities</h2>
                <div className="probabilities">
                  {Object.entries(probabilities).map(([cls, prob]) => (
                    <div key={cls} className="prob-row">
                      <span className="prob-class">{cls}</span>
                      <span className="prob-value">{(prob * 100).toFixed(2)}%</span>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
