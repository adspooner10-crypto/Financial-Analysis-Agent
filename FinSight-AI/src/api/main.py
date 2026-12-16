
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.agents.graph import run_agent


app = FastAPI(
    title="FinSight AI API",
    description="AI-powered personal and business financial analytics API.",
    version="1.0.0",
)


class FinancialQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=1000,
        description="The financial question to analyze."
    )

    profile_type: str = Field(
        default="personal",
        description="Financial profile: personal or business."
    )


@app.get("/")
def root():
    return {
        "application": "FinSight AI",
        "status": "online",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "FinSight AI API",
    }


@app.post("/ask")
def ask_financial_question(request: FinancialQuestion):
    profile = request.profile_type.lower().strip()

    if profile not in ["personal", "business"]:
        raise HTTPException(
            status_code=400,
            detail="Profile must be personal or business."
        )

    try:
        response = run_agent(
            question=request.question,
            profile_type=profile,
        )

        return {
            "profile_type": profile,
            "question": request.question,
            "response": response,
            "status": "success",
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )
