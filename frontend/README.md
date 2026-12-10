# EstateAI 🏡

### AI-Powered House Price Prediction for Noida & Greater Noida

EstateAI is a machine learning-based web application that predicts residential property listing prices in Noida and Greater Noida. It combines a tuned Random Forest regression model with a React frontend, FastAPI backend, and an AI-powered real-estate chatbot.

🌐 **Live Demo:** https://estateai-frontend.vercel.app/

💻 **GitHub Repository:** https://github.com/raj969961/EstateAI

---

## ✨ Features

- **House Price Prediction:** Estimate property prices using property details.
- **Location-Based Inputs:** Supports locality, sector, society and other property attributes.
- **AI Real-Estate Chatbot:** Ask questions about Noida and Greater Noida real estate.
- **Machine Learning Model:** Uses a tuned Random Forest Regressor.
- **REST API:** FastAPI backend for prediction and chatbot functionality.
- **Responsive Web Interface:** React-based frontend.
- **Cloud Deployment:** Frontend and backend deployed on Vercel.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, Random Forest |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite |
| UI & Animation | Framer Motion, Lucide React |
| AI Chatbot | Groq API |
| Model Storage | Joblib |
| Deployment | Vercel |
| Version Control | Git, GitHub |

## 🧠 Machine Learning

The project uses a tuned Random Forest Regressor to estimate residential property listing prices.

**Dataset and preprocessing**
- Dataset: Indian house-price listings dataset.
- Target region: Noida and Greater Noida.
- Approximately 5,700 cleaned property records.
- Data cleaning, missing-value handling and feature engineering.
- Categorical feature encoding using one-hot encoding.

**Model Evaluation**

| Metric | Result |
|---|---:|
| Cross-Validation R² | 0.8324 |
| Test R² | 0.7756 |
| Test MAE | ₹12.27 lakh |
| Test RMSE | ₹32.97 lakh |
| Training R² | 0.9771 |

**What do these metrics mean?**
- R² measures how well the model explains variation in property prices.
- MAE represents the average absolute prediction error.
- RMSE penalizes larger prediction errors more heavily.
- Cross-validation evaluates performance across multiple data splits.

These are evaluation results from the model's recorded experiment, not a guarantee of future prediction accuracy.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Prediction API]
    D --> E[Preprocessing Pipeline]
    E --> F[Trained Random Forest Model]
    F --> G[Predicted Property Price]
    G --> B

    B --> H[Chatbot Interface]
    H --> I[Chat API]
    I --> J[Groq API]
    J --> K[AI Response]
    K --> B
```

### How it works

1. The user enters property details through the React interface.
2. The frontend sends a request to the FastAPI backend.
3. The backend processes the input and passes it to the trained ML pipeline.
4. The Random Forest model generates an estimated listing price.
5. The result is returned to the frontend.
6. For real-estate questions, the chatbot sends a request to the backend, which communicates with Groq and returns an AI-generated response.

## 📂 Project Structure

```text
EstateAI/
│
├── backend/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── ChatWidget.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── index.html
│
├── models/
│   └── estateai_rf_tuned.pkl
│
├── notebooks/
│
├── pyproject.toml
├── vercel.json
├── .gitignore
└── README.md
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/raj969961/EstateAI.git
cd EstateAI
```

### 2. Set up the Python environment

Use Python 3.12.

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

### 3. Configure environment variables

Create a `.env` file inside the `backend` directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Keep API keys private. Never commit `.env` to GitHub.

### 4. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL shown by Vite, usually:

```text
http://localhost:5173
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Application and model health check |
| POST | `/predict` | Predict residential property price |
| POST | `/chat` | Real-estate chatbot interaction |

Interactive API documentation is available at `/docs` when the backend is running.

## ☁️ Deployment

- **Frontend:** Vercel
- **Backend:** Vercel
- **ML Model:** Loaded by the backend
- **Chatbot:** Groq API

Live application: https://estateai-frontend.vercel.app/

## 🔮 Future Improvements

- Expand the dataset with more recent property listings.
- Improve prediction performance through additional feature engineering.
- Add model explainability using SHAP.
- Introduce interactive locality-wise price analysis.
- Add more property insights and comparison features.

## ⚠️ Disclaimer

EstateAI provides estimated residential property listing prices for educational and informational purposes. Predictions are based on historical listing data and should not be considered verified transaction prices, professional property valuations, or financial advice.

---

## 👨‍💻 Author

**Raj Shukla**

GitHub: https://github.com/raj969961