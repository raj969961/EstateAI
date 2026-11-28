
# EstateAI 🏡

AI-powered house price prediction platform for Noida and Greater Noida.

## About

EstateAI uses Machine Learning to estimate residential property listing prices based on property details such as area, BHK, bathrooms, locality, society and furnishing.

## Tech Stack

- Python
- Pandas, NumPy
- Scikit-learn
- Random Forest Regressor
- FastAPI
- React (planned)
- Vercel / Render (deployment planned)

## Machine Learning

- Dataset: Indian House Prices (Kaggle)
- Region: Noida and Greater Noida
- Model: Tuned Random Forest Regressor
- Cross-validation R²: 83.24%
- Test R²: 77.56%
- Test MAE: Approximately ₹12.27 lakh

Note: Predictions are estimates of listing prices, not verified transaction prices.

## Project Structure

```text
EstateAI/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── data/
├── models/
│   └── estateai_rf_tuned.pkl
├── notebooks/
├── .gitignore
└── README.md
```

## Run Locally

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd EstateAI
```

### 2. Install dependencies

```bash
pip install -r backend/requirements.txt
```

Use a compatible Python environment (Python 3.12).

### 3. Start the API

```bash
uvicorn backend.main:app --reload
```

### 4. Open Swagger documentation

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API welcome |
| GET | /health | Health check |
| POST | /predict | Predict property price |

## Future Improvements

- Interactive React frontend
- AI property chatbot
- Property price explanations
- Live cloud deployment
- Improved model explainability

## Disclaimer

EstateAI provides estimated property listing prices for educational and informational purposes. Predictions should not be treated as professional property valuations.
