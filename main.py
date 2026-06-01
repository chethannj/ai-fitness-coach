"""
main.py — FastAPI backend for AI Workout & Meal Plan Generator (Groq edition).
Run with: python -m uvicorn main:app --reload

Changes from OpenAI version:
  - Imports GROQ_MODEL from planner.py to expose in API responses
  - /info endpoint added to show which Groq model is active
  - Everything else is identical
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Optional

from planner  import (calculate_stats, generate_workout_plan,
                       generate_meal_plan, generate_shopping_list, GROQ_MODEL)
from exporter import export_fitness_pdf


app = FastAPI(
    title="AI Fitness Planner API (Groq)",
    description="Powered by Groq + Llama 3.3 70B",
    version="2.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request model ──────────────────────────────────────────────
class UserProfile(BaseModel):
    name:             str           = "User"
    age:              int           = Field(..., ge=16, le=80)
    gender:           str           = "male"
    weight_kg:        float         = Field(..., ge=30, le=300)
    height_cm:        float         = Field(..., ge=100, le=250)
    goal:             str           = "weight_loss"
    experience:       str           = "Beginner"
    equipment:        str           = "No equipment (bodyweight only)"
    days_per_week:    int           = Field(3, ge=1, le=7)
    session_minutes:  int           = Field(45, ge=15, le=120)
    activity_level:   str           = "moderate"
    diet:             Optional[str] = "No restrictions"
    dislikes:         Optional[str] = "None"
    cooking_skill:    Optional[str] = "Intermediate"
    budget:           Optional[str] = "Moderate"
    injuries:         Optional[str] = "None"


# ── Health check ───────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "status":   "ok",
        "message":  "AI Fitness Planner API (Groq edition) is running.",
        "provider": "Groq",
        "model":    GROQ_MODEL,
    }


# ── Model info ─────────────────────────────────────────────────
@app.get("/info")
def info():
    """Shows which Groq model is active and available alternatives."""
    return {
        "provider":      "Groq",
        "active_model":  GROQ_MODEL,
        "alternatives": [
            {"id": "llama-3.3-70b-versatile",  "note": "Best quality — recommended"},
            {"id": "llama-3.1-8b-instant",      "note": "Ultra fast, lighter tasks"},
            {"id": "mixtral-8x7b-32768",         "note": "Long context (32k tokens)"},
            {"id": "gemma2-9b-it",               "note": "Google model via Groq"},
        ],
        "cost": "Free tier available at console.groq.com",
    }


# ── Calculate stats (instant — no AI) ─────────────────────────
@app.post("/calculate-stats")
def calc_stats(profile: UserProfile):
    """BMI, BMR, TDEE, and macro targets. No API call — instant."""
    stats = calculate_stats(
        age=profile.age, weight_kg=profile.weight_kg,
        height_cm=profile.height_cm, gender=profile.gender,
        goal=profile.goal, activity_level=profile.activity_level,
    )
    return {"success": True, "stats": stats}


# ── Generate full plan ─────────────────────────────────────────
@app.post("/generate-plan")
def generate_plan(profile: UserProfile):
    """
    Full 4-week workout + 7-day meal plan + shopping list as JSON.
    Makes 3 Groq API calls sequentially.
    """
    try:
        profile_dict = profile.model_dump()

        stats = calculate_stats(
            age=profile.age, weight_kg=profile.weight_kg,
            height_cm=profile.height_cm, gender=profile.gender,
            goal=profile.goal, activity_level=profile.activity_level,
        )
        workout_plan  = generate_workout_plan(profile_dict, stats)
        meal_plan     = generate_meal_plan(profile_dict, stats)
        shopping_list = generate_shopping_list(meal_plan)

        return {
            "success":       True,
            "model":         GROQ_MODEL,
            "provider":      "Groq",
            "stats":         stats,
            "workout_plan":  workout_plan,
            "meal_plan":     meal_plan,
            "shopping_list": shopping_list,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Plan generation failed: {e}")


# ── Generate + return PDF ──────────────────────────────────────
@app.post("/generate-pdf")
def generate_pdf(profile: UserProfile):
    """Full pipeline — generates plan AND returns a downloadable PDF."""
    try:
        profile_dict = profile.model_dump()

        stats         = calculate_stats(
            age=profile.age, weight_kg=profile.weight_kg,
            height_cm=profile.height_cm, gender=profile.gender,
            goal=profile.goal, activity_level=profile.activity_level,
        )
        workout_plan  = generate_workout_plan(profile_dict, stats)
        meal_plan     = generate_meal_plan(profile_dict, stats)
        shopping_list = generate_shopping_list(meal_plan)

        pdf_bytes = export_fitness_pdf(
            user_profile  = profile_dict,
            stats         = stats,
            workout_plan  = workout_plan,
            meal_plan     = meal_plan,
            shopping_list = shopping_list,
        )

        filename = f"{profile.name.replace(' ', '_')}_fitness_plan.pdf"
        return Response(
            content    = pdf_bytes,
            media_type = "application/pdf",
            headers    = {"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {e}")
