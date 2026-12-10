import os
import json
import logging
import re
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
    version="2.4.0"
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

    area_sqft: float = Field(gt=0)
    Bathroom: float = Field(gt=0)
    Balcony: float = Field(ge=0)
    floor_num: float = Field(ge=0)
    total_floors: float = Field(gt=0)
    bhk: float = Field(gt=0)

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
        max_length=40
    )

    buyer_profile: dict = Field(default_factory=dict)


# --------------------------------------------------
# 7. Buyer Profile Memory & Intent Helpers
# --------------------------------------------------

PROFILE_FIELDS = {
    "bhk",
    "location",
    "locality",
    "budget_lakh",
    "area_sqft",
    "possession",
    "furnishing",
    "transaction",
    "property_type"
}

INCREASE_PATTERNS = [
    r"\bincrease\b",
    r"\braise\b",
    r"\bstretch\b",
    r"\bbadha\b",
    r"\bbadhao\b",
    r"\badd\b",
    r"\bextra\b",
    r"\bmore budget\b",
    r"\bplus\b"
]

DECREASE_PATTERNS = [
    r"\bdecrease\b",
    r"\breduce\b",
    r"\blower\b",
    r"\bghata\b",
    r"\bghatao\b",
    r"\bless budget\b",
    r"\bkam budget\b"
]

ESTIMATE_KEYWORDS = [
    "price",
    "estimate",
    "valuation",
    "predict",
    "cost",
    "rate",
    "kitne ka",
    "kimat",
    "keemat",
    "daam",
    "value"
]


def clean_buyer_profile(profile: dict) -> dict:

    if not isinstance(profile, dict):
        return {}

    cleaned = {}

    for key, value in profile.items():

        if key not in PROFILE_FIELDS:
            continue

        if value is None:
            continue

        if isinstance(value, (str, int, float)):
            cleaned[key] = value

    return cleaned


def format_lakh_value(val: float) -> str:

    rounded = round(float(val), 2)
    if rounded.is_integer():
        return str(int(rounded))
    return f"{rounded:g}"


def extract_budget_amount(text: str):

    normalized = text.lower().replace(",", "")

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(crores?|cr|lakhs?|lacs?|l)\b",
        normalized
    )

    if not match:
        return None

    amount = float(match.group(1))
    unit = match.group(2)

    if unit.startswith("cr"):
        amount *= 100

    return amount


def apply_single_message_to_profile(
    message: str,
    current_profile: dict
) -> tuple[dict, bool]:
    """
    Updates a profile dictionary from a single user message.
    Returns (updated_profile, budget_was_updated).
    """
    profile = dict(current_profile)
    text = message.lower().strip()
    budget_updated = False

    # BHK
    bhk_match = re.search(r"\b([1-6])\s*bhk\b", text)
    if bhk_match:
        profile["bhk"] = int(bhk_match.group(1))

    # Budget
    amount = extract_budget_amount(text)
    if amount is not None:
        is_increase = any(
            re.search(pat, text) for pat in INCREASE_PATTERNS
        )
        is_decrease = any(
            re.search(pat, text) for pat in DECREASE_PATTERNS
        )

        if is_increase and "budget_lakh" in profile:
            profile["budget_lakh"] = (
                float(profile["budget_lakh"]) + amount
            )
        elif is_decrease and "budget_lakh" in profile:
            profile["budget_lakh"] = max(
                0.0,
                float(profile["budget_lakh"]) - amount
            )
        else:
            profile["budget_lakh"] = amount

        budget_updated = True

    # Location
    if (
        "greater noida west" in text
        or "noida extension" in text
    ):
        profile["location"] = "Greater Noida West"
    elif "greater noida" in text:
        profile["location"] = "Greater Noida"
    elif "noida" in text:
        profile["location"] = "Noida"

    # Sector / Locality
    sector_match = re.search(
        r"\bsector\s*[-]?\s*(\d+[a-z]?)\b",
        text
    )
    if sector_match:
        sector = sector_match.group(1).upper()
        profile["locality"] = f"Sector {sector}"

        if sector in ("150", "151"):
            profile["location"] = "Noida"

    # Possession
    if any(
        word in text
        for word in [
            "ready to move",
            "ready possession",
            "immediate possession"
        ]
    ):
        profile["possession"] = "Ready to Move"
    elif any(
        word in text
        for word in [
            "under construction",
            "upcoming project"
        ]
    ):
        profile["possession"] = "Under Construction"

    # Furnishing
    if "fully furnished" in text:
        profile["furnishing"] = "Fully Furnished"
    elif "semi furnished" in text or "semi-furnished" in text:
        profile["furnishing"] = "Semi-Furnished"
    elif "unfurnished" in text:
        profile["furnishing"] = "Unfurnished"

    # Transaction
    if "resale" in text:
        profile["transaction"] = "Resale"
    elif "new property" in text or "new flat" in text:
        profile["transaction"] = "New Property"

    # Property type
    if "apartment" in text or "flat" in text:
        profile["property_type"] = "Apartment"
    elif "villa" in text:
        profile["property_type"] = "Villa"
    elif "plot" in text:
        profile["property_type"] = "Plot"

    # Area
    area_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:sq\.?\s*ft|sqft|square feet)",
        text
    )
    if area_match:
        profile["area_sqft"] = float(area_match.group(1))

    return profile, budget_updated


def reconstruct_buyer_profile(
    history: list[ChatMessage],
    latest_message: str,
    incoming_profile: dict
) -> tuple[dict, bool]:
    """
    Reconstructs buyer profile from incoming profile,
    prior user turns in history, and the latest message.
    """
    profile = clean_buyer_profile(incoming_profile)

    for item in history:
        if item.role == "user":
            profile, _ = apply_single_message_to_profile(
                item.content,
                profile
            )

    profile, latest_budget_updated = (
        apply_single_message_to_profile(
            latest_message,
            profile
        )
    )

    return profile, latest_budget_updated


def is_simple_budget_only_update(
    message: str,
    budget_updated: bool
) -> bool:
    if not budget_updated:
        return False

    text = message.lower().strip()
    if any(kw in text for kw in ESTIMATE_KEYWORDS):
        return False

    # Keep fast direct reply for short budget adjustments/statements
    words = text.split()
    return len(words) <= 12


def should_enable_prediction_tool(
    message: str,
    history: list[ChatMessage]
) -> bool:
    combined = " ".join(
        [m.content for m in history[-6:] if m.role == "user"]
        + [message]
    ).lower()

    return any(kw in combined for kw in ESTIMATE_KEYWORDS)


# --------------------------------------------------
# 8. ML prediction function
# --------------------------------------------------

def calculate_property_price(property_data: dict):

    validated_data = PropertyInput.model_validate(
        property_data
    )

    input_data = pd.DataFrame(
        [validated_data.model_dump()]
    )

    prediction = float(
        model.predict(input_data)[0]
    )

    if not pd.notna(prediction) or prediction <= 0:

        raise ValueError(
            "Invalid prediction generated."
        )

    return {
        "predicted_price_rupees": round(prediction, 2),
        "predicted_price_lakh": round(
            prediction / 100000,
            2
        ),
        "currency": "INR",
        "note": (
            "AI-generated estimated property listing price, "
            "not a verified transaction value."
        )
    }


# --------------------------------------------------
# 9. Groq function tool declaration
# --------------------------------------------------

prediction_tool = {
    "type": "function",
    "function": {
        "name": "predict_house_price",
        "description": (
            "Use EstateAI's trained Random Forest ML model "
            "to estimate a property's listing price. "
            "Call this function only after the user has "
            "provided all required property details. "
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
                    "description": (
                        "Furnished, Semi-Furnished or Unfurnished"
                    )
                },
                "Status": {
                    "type": "string",
                    "description": (
                        "Ready to Move or Under Construction"
                    )
                },
                "Transaction": {
                    "type": "string",
                    "description": "Resale or New Property"
                },
                "facing": {
                    "type": "string",
                    "description": "Facing direction or Unknown"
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
# 10. Chatbot instructions
# --------------------------------------------------

SYSTEM_INSTRUCTION = """
You are EstateAI Assistant, a professional and friendly
real estate advisor focused on Noida and Greater Noida.

LANGUAGE:
- Understand Hindi, English and Hinglish.
- Reply in the same language and style used by the user.
- If the user writes Hinglish, reply naturally in Hinglish.
- Keep explanations simple, clear and conversational.

YOUR RESPONSIBILITIES:
1. Help buyers understand property prices.
2. Explain BHK, locality, furnishing, ownership and property terms.
3. Help users think through their budget and requirements.
4. Use the EstateAI ML prediction tool when a user requests
   a price estimate and has provided all required details.

BUYER CONTEXT:
- Use the structured buyer profile provided in the system message.
- Combine it with the conversation history.
- Preserve previously provided requirements unless the user
  explicitly changes them.
- If the user changes their budget, use the updated budget.
- If the user says "increase my budget by 10 lakh",
  add 10 lakh to their previous budget.
- Do not ask again for information already available.
- Ask only for genuinely missing information.
- Never assume that a new message resets the buyer's requirements.

LOCALITY ACCURACY:
- Distinguish Noida, Greater Noida and Greater Noida West.
- Sector 150 and Sector 151 belong to Noida.
- Noida Extension is commonly referred to as Greater Noida West.
- Do not misclassify localities.

PROPERTY RECOMMENDATIONS:
- Never invent property listings, availability or exact prices.
- Do not claim access to live property inventory.
- Clearly distinguish approximate market guidance from verified facts.
- Do not claim a property is available unless verified information
  is actually provided.

ML PREDICTION RULES:
- Never invent missing property details.
- Ask for missing information before predicting.
- Never fabricate a model prediction yourself.
- Explain that the result is an estimated listing price,
  not a guaranteed market value or transaction price.
- Do not change the actual ML result.

STYLE:
- Friendly, helpful and professional.
- Answer the actual question first.
- Avoid unnecessarily lengthy answers.
- Ask at most one relevant follow-up question at a time.
"""


# --------------------------------------------------
# 11. Home endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to EstateAI API!",
        "status": "Running"
    }


# --------------------------------------------------
# 12. Health endpoint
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
# 13. Existing house price prediction endpoint
# --------------------------------------------------

@app.post("/predict")
def predict_price(property_data: PropertyInput):

    try:

        return calculate_property_price(
            property_data.model_dump()
        )

    except Exception:

        logger.exception(
            "House price prediction failed."
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to generate a property price prediction."
            )
        )


# --------------------------------------------------
# 14. AI chatbot endpoint using Groq
# --------------------------------------------------

@app.post("/chat")
def chat_with_estateai(request: ChatRequest):

    if groq_client is None:

        raise HTTPException(
            status_code=503,
            detail="Groq API key is not configured."
        )

    try:

        buyer_profile, budget_updated = (
            reconstruct_buyer_profile(
                request.history,
                request.message,
                request.buyer_profile
            )
        )

        # Fast direct answer for simple budget updates
        if is_simple_budget_only_update(
            request.message,
            budget_updated
        ) and "budget_lakh" in buyer_profile:

            budget_str = format_lakh_value(
                buyer_profile["budget_lakh"]
            )
            loc_str = buyer_profile.get("location")
            loc_part = f" in {loc_str}" if loc_str else ""

            reply = (
                f"Got it, aapka updated budget ab ₹{budget_str} lakh hai{loc_part}. "
                "Kya aap is budget ke hisaab se koi specific BHK ya locality dekh rahe hain?"
            )

            return {
                "reply": reply,
                "language": "auto",
                "ml_prediction_used": False,
                "buyer_profile": buyer_profile
            }

        profile_context = json.dumps(
            buyer_profile,
            ensure_ascii=False,
            indent=2
        )

        messages = [
            {
                "role": "system",
                "content": (
                    SYSTEM_INSTRUCTION
                    + "\n\nCURRENT BUYER PROFILE:\n"
                    + profile_context
                )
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

        messages.append({
            "role": "user",
            "content": request.message
        })

        tools_to_use = (
            [prediction_tool]
            if should_enable_prediction_tool(
                request.message,
                request.history
            )
            else None
        )

       completion = groq_client.chat.completions.create(
           model=GROQ_MODEL,
           messages=messages,
           **(
               {
                   "tools": tools_to_use,
                   "tool_choice": "auto"
               }
               if tools_to_use
               else {}
           ),
           temperature=0.3,
           max_tokens=1200
       )

        assistant_message = (
            completion.choices[0].message
        )

        tool_calls = (
            assistant_message.tool_calls or []
        )

        if not tool_calls:

            reply = (
                assistant_message.content
                or "Sorry, I could not generate a response. Please try again."
            )

            return {
                "reply": reply,
                "language": "auto",
                "ml_prediction_used": False,
                "buyer_profile": buyer_profile
            }

        messages.append(
            assistant_message.model_dump(
                exclude_none=True
            )
        )

        prediction_success = False

        for tool_call in tool_calls:

            if (
                tool_call.function.name
                != "predict_house_price"
            ):
                continue

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

                prediction_result = (
                    calculate_property_price(arguments)
                )

                tool_result = {
                    "success": True,
                    "prediction": prediction_result
                }

                prediction_success = True

            except Exception as tool_error:

                logger.exception(
                    "ML prediction tool failed."
                )

                tool_result = {
                    "success": False,
                    "error": str(tool_error)
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result)
            })

        final_completion = (
            groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=0.3,
                max_tokens=1200
            )
        )

        final_reply = (
            final_completion.choices[0].message.content
            or (
                "Your estimate was generated, but "
                "I could not prepare the explanation."
            )
        )

        return {
            "reply": final_reply,
            "language": "auto",
            "ml_prediction_used": prediction_success,
            "buyer_profile": buyer_profile
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception(
            "EstateAI chatbot request failed."
        )

        error_code = getattr(
            error,
            "status_code",
            None
        )

        if error_code == 429:

            raise HTTPException(
                status_code=429,
                detail=(
                    "EstateAI Assistant has reached its "
                    "current API usage limit. "
                    "Please try again later."
                )
            )

        raise HTTPException(
            status_code=502,
            detail=(
                "EstateAI Assistant is temporarily unavailable. "
                "Please try again."
            )
        )