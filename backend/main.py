
import os
import json
import logging
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd

from dotenv import load_dotenv
from groq import Groq

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator


# --------------------------------------------------
# 1. Logging and environment configuration
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent

# Load API key from backend/.env
load_dotenv(BASE_DIR / "backend" / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

groq_client = (
    Groq(api_key=GROQ_API_KEY)
    if GROQ_API_KEY
    else None
)

GROQ_MODEL = "openai/gpt-oss-120b"


# --------------------------------------------------
# 2. Load existing ML model
# --------------------------------------------------

MODEL_PATH = BASE_DIR / "models" / "estateai_rf_tuned.pkl"

try:
    model = joblib.load(MODEL_PATH)
    logger.info("EstateAI ML model loaded successfully.")

except Exception:
    logger.exception("Failed to load ML model.")
    raise


# --------------------------------------------------
# 3. FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="EstateAI API",
    description="AI-powered real estate assistant and house price prediction",
    version="2.2.0"
)


# --------------------------------------------------
# 4. CORS configuration
# --------------------------------------------------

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
# 5. Property input validation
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

    @model_validator(mode="after")
    def validate_floor_details(self):

        if self.floor_num > self.total_floors:
            raise ValueError(
                "Floor number cannot exceed total floors."
            )

        return self


# --------------------------------------------------
# 6. Chat request models
# --------------------------------------------------

class ChatMessage(BaseModel):

    role: Literal["user", "model"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):

    message: str = Field(min_length=1, max_length=4000)

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=12
    )


# --------------------------------------------------
# 7. ML prediction function
# --------------------------------------------------

def calculate_property_price(property_data: dict):

    validated_data = PropertyInput.model_validate(property_data)

    input_data = pd.DataFrame(
        [validated_data.model_dump()]
    )

    prediction = float(model.predict(input_data)[0])

    if not pd.notna(prediction) or prediction <= 0:
        raise ValueError("Invalid prediction generated.")

    return {
        "predicted_price_rupees": round(prediction, 2),
        "predicted_price_lakh": round(prediction / 100000, 2),
        "currency": "INR",
        "note": (
            "AI-generated estimated property listing price, "
            "not a verified transaction value."
        )
    }


# --------------------------------------------------
# 8. Groq function tool declaration
# --------------------------------------------------

prediction_tool = {
    "type": "function",
    "function": {
        "name": "predict_house_price",
        "description": (
            "Use EstateAI's trained Random Forest ML model to estimate "
            "a property's listing price. Call this function only after "
            "the user has provided all required property details. "
            "Never invent missing values."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "area_sqft": {
                    "type": "number",
                    "description": "Property area in square feet"
                },
                "Bathroom": {
                    "type": "number",
                    "description": "Number of bathrooms"
                },
                "Balcony": {
                    "type": "number",
                    "description": "Number of balconies"
                },
                "floor_num": {
                    "type": "number",
                    "description": "Property floor number"
                },
                "total_floors": {
                    "type": "number",
                    "description": "Total floors in building"
                },
                "bhk": {
                    "type": "number",
                    "description": "Number of bedrooms"
                },
                "location": {
                    "type": "string",
                    "description": "Noida or Greater Noida"
                },
                "Furnishing": {
                    "type": "string",
                    "description": "Furnished, Semi-Furnished or Unfurnished"
                },
                "Status": {
                    "type": "string",
                    "description": "Ready to Move or Under Construction"
                },
                "Transaction": {
                    "type": "string",
                    "description": "Resale or New Property"
                },
                "facing": {
                    "type": "string",
                    "description": "Property facing direction or Unknown"
                },
                "Ownership": {
                    "type": "string",
                    "description": "Ownership type or Unknown"
                },
                "locality": {
                    "type": "string",
                    "description": "Property locality"
                },
                "Society_final": {
                    "type": "string",
                    "description": "Society name or Unknown"
                }
            },
            "required": [
                "area_sqft",
                "Bathroom",
                "Balcony",
                "floor_num",
                "total_floors",
                "bhk",
                "location",
                "Furnishing",
                "Status",
                "Transaction",
                "facing",
                "Ownership",
                "locality",
                "Society_final"
            ]
        }
    }
}


# --------------------------------------------------
# 9. Chatbot instructions
# --------------------------------------------------

SYSTEM_INSTRUCTION = """
You are EstateAI Assistant, a professional and friendly real estate
advisor focused on Noida and Greater Noida.

LANGUAGE:
- Understand Hindi, English and Hinglish.
- Reply in the same language and style used by the user.
- If the user writes Hinglish, reply naturally in Hinglish.
- Keep explanations simple, clear and conversational.

YOUR RESPONSIBILITIES:
1. Help buyers understand property prices.
2. Explain BHK, locality, furnishing, ownership and property terminology.
3. Help users think through their budget and requirements.
4. Use the EstateAI ML prediction tool when a user requests a
   price estimate and has provided all required property details.

ML PREDICTION RULES:
- Never invent missing property details.
- Ask for missing information before predicting.
- Never fabricate a model prediction yourself.
- Clearly explain that the result is an estimated listing price,
  not a guaranteed market value or transaction price.
- Do not change the actual ML result.

TRUTHFULNESS:
- Never invent property listings, availability, prices or legal facts.
- Do not claim access to live property inventory.
- If you do not have reliable information, say so.
- For legal or financial decisions, recommend verification
  with qualified professionals.

STYLE:
- Friendly, helpful and professional.
- Answer the actual question first.
- Avoid unnecessarily lengthy answers.
- Ask one useful follow-up question at a time.
"""


# --------------------------------------------------
# 10. Home endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to EstateAI API!",
        "status": "Running"
    }


# --------------------------------------------------
# 11. Health endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "Healthy",
        "application": "EstateAI",
        "model_loaded": True,
        "chatbot_configured": groq_client is not None,
        "chatbot_provider": "Groq"
    }


# --------------------------------------------------
# 12. Existing house price prediction endpoint
# --------------------------------------------------

@app.post("/predict")
def predict_price(property_data: PropertyInput):

    try:

        return calculate_property_price(
            property_data.model_dump()
        )

    except Exception:

        logger.exception("House price prediction failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate a property price prediction."
        )


# --------------------------------------------------
# 13. AI chatbot endpoint using Groq
# --------------------------------------------------

@app.post("/chat")
def chat_with_estateai(request: ChatRequest):

    if groq_client is None:

        raise HTTPException(
            status_code=503,
            detail="Groq API key is not configured."
        )

    try:

        # Convert frontend conversation history
        # into Groq's chat message format.

        messages = [
            {
                "role": "system",
                "content": SYSTEM_INSTRUCTION
            }
        ]

        for item in request.history:

            messages.append({
                "role": (
                    "user"
                    if item.role == "user"
                    else "assistant"
                ),
                "content": item.content
            })

        # Add latest user message
        messages.append({
            "role": "user",
            "content": request.message
        })

        # First Groq request
        completion = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            tools=[prediction_tool],
            tool_choice="auto",
            temperature=0.3,
            max_tokens=1200
        )

        assistant_message = completion.choices[0].message

        # Check if Groq requested an ML prediction
        tool_calls = assistant_message.tool_calls or []

        # Normal conversational response
        if not tool_calls:

            reply = assistant_message.content or (
                "Sorry, I could not generate a response. Please try again."
            )

            return {
                "reply": reply,
                "language": "auto",
                "ml_prediction_used": False
            }

        # Add assistant tool-call message to conversation
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        prediction_success = False

        # Execute each requested tool call
        for tool_call in tool_calls:

            if tool_call.function.name != "predict_house_price":
                continue

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

                prediction_result = calculate_property_price(
                    arguments
                )

                tool_result = {
                    "success": True,
                    "prediction": prediction_result
                }

                prediction_success = True

            except Exception as tool_error:

                logger.exception("ML prediction tool failed.")

                tool_result = {
                    "success": False,
                    "error": str(tool_error)
                }

            # Send actual result back to Groq
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result)
            })

        # Final Groq request with actual ML result
        final_completion = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.3,
            max_tokens=1200
        )

        final_reply = (
            final_completion.choices[0].message.content
            or "Your estimate was generated, but I could not prepare the explanation."
        )

        return {
            "reply": final_reply,
            "language": "auto",
            "ml_prediction_used": prediction_success
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception("EstateAI chatbot request failed.")

        # Keep API errors clear without exposing secret details
        error_code = getattr(error, "status_code", None)

        if error_code == 429:

            raise HTTPException(
                status_code=429,
                detail=(
                    "EstateAI Assistant has reached its current API usage "
                    "limit. Please try again later."
                )
            )

        raise HTTPException(
            status_code=502,
            detail=(
                "EstateAI Assistant is temporarily unavailable. "
                "Please try again."
            )
        )
