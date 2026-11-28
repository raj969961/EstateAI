
import os
import logging
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator


# --------------------------------------------------
# 1. Logging configuration
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. Load the trained ML model
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "estateai_rf_tuned.pkl"

try:
    model = joblib.load(MODEL_PATH)
    logger.info("EstateAI ML model loaded successfully.")

except Exception:
    logger.exception("Failed to load the EstateAI ML model.")
    raise


# --------------------------------------------------
# 3. Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="EstateAI API",
    description="AI-powered house price prediction for Noida and Greater Noida",
    version="1.0.0"
)


# --------------------------------------------------
# 4. Configure CORS
# --------------------------------------------------

# Local React development URLs are allowed by default.
# Later, we will add the deployed Vercel URL using
# the CORS_ORIGINS environment variable.

allowed_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
).split(",")

allowed_origins = [
    origin.strip()
    for origin in allowed_origins
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)


# --------------------------------------------------
# 5. Define property input validation
# --------------------------------------------------

class PropertyInput(BaseModel):

    # Numerical features
    area_sqft: float = Field(gt=0)
    Bathroom: float = Field(gt=0)
    Balcony: float = Field(ge=0)
    floor_num: float = Field(ge=0)
    total_floors: float = Field(gt=0)
    bhk: float = Field(gt=0)

    # Categorical features
    location: str = Field(min_length=1)
    Furnishing: str = Field(min_length=1)
    Status: str = Field(min_length=1)
    Transaction: str = Field(min_length=1)
    facing: str = "Unknown"
    Ownership: str = "Unknown"
    locality: str = Field(min_length=1)
    Society_final: str = "Unknown"

    # Validate floor details together.
    @model_validator(mode="after")
    def validate_floor_details(self):

        if self.floor_num > self.total_floors:
            raise ValueError(
                "Floor number cannot exceed total floors."
            )

        return self


# --------------------------------------------------
# 6. Home endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to EstateAI API!",
        "status": "Running"
    }


# --------------------------------------------------
# 7. Health check endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "Healthy",
        "application": "EstateAI",
        "model_loaded": True
    }


# --------------------------------------------------
# 8. House price prediction endpoint
# --------------------------------------------------

@app.post("/predict")
def predict_price(property_data: PropertyInput):

    try:

        # Convert property details into a DataFrame.
        input_data = pd.DataFrame(
            [property_data.model_dump()]
        )

        # Generate prediction using the trained pipeline.
        prediction = float(model.predict(input_data)[0])

        # Ensure prediction is a valid positive number.
        if not pd.notna(prediction) or prediction <= 0:
            raise ValueError("Invalid prediction generated.")

        # Return estimated listing price.
        return {
            "predicted_price_rupees": round(prediction, 2),
            "predicted_price_lakh": round(prediction / 100000, 2),
            "currency": "INR",
            "note": "This is an estimated property listing price."
        }

    except Exception:

        logger.exception("House price prediction failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate a property price prediction."
        )
