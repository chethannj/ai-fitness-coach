"""
planner.py — AI Workout & Meal Plan Generator (Groq edition)
Uses Groq's blazing-fast inference instead of OpenAI.

Model used: llama-3.3-70b-versatile
  - Free tier available at console.groq.com
  - ~500 tokens/sec — typically 3–5x faster than GPT-4o
  - Supports JSON mode via response_format

Key change from OpenAI version:
  - `from openai import OpenAI`  →  `from groq import Groq`
  - `OPENAI_API_KEY`             →  `GROQ_API_KEY`
  - model `"gpt-4o"`             →  `"llama-3.3-70b-versatile"`
  - Everything else is identical — Groq's SDK mirrors OpenAI's API.
"""

from groq import Groq
from dotenv import load_dotenv
import json, os

load_dotenv()

# ── Client init ────────────────────────────────────────────────
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── Model config ───────────────────────────────────────────────
# Swap this one line to switch models:
# "llama-3.3-70b-versatile"   — best quality, recommended
# "llama-3.1-8b-instant"      — ultra fast, lighter tasks
# "mixtral-8x7b-32768"        — long context (32k tokens)
# "gemma2-9b-it"              — Google's model via Groq
GROQ_MODEL = "llama-3.3-70b-versatile"


# ── Constants ──────────────────────────────────────────────────
GOALS = {
    "weight_loss":  "Lose weight and burn fat",
    "muscle_gain":  "Build muscle and increase strength",
    "endurance":    "Improve cardio endurance and stamina",
    "maintenance":  "Maintain current fitness and stay healthy",
    "flexibility":  "Improve flexibility and mobility",
}

EXPERIENCE_LEVELS = ["Beginner", "Intermediate", "Advanced"]

EQUIPMENT_OPTIONS = [
    "No equipment (bodyweight only)",
    "Dumbbells only",
    "Full gym access",
    "Resistance bands",
    "Barbell + plates",
    "Pull-up bar",
]

DIET_OPTIONS = [
    "No restrictions",
    "Vegetarian",
    "Vegan",
    "Gluten-free",
    "Dairy-free",
    "Keto",
    "Paleo",
    "Halal",
    "Kosher",
]


# ── BMI & calorie calculator (no API — instant) ────────────────
def calculate_stats(age: int, weight_kg: float, height_cm: float,
                    gender: str, goal: str, activity_level: str) -> dict:
    """
    Calculate BMI, BMR (Mifflin-St Jeor), TDEE, and macro targets.
    Runs instantly with zero API cost — used for live UI preview.
    """
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)
    bmi_category = (
        "Underweight" if bmi < 18.5 else
        "Normal weight" if bmi < 25 else
        "Overweight" if bmi < 30 else
        "Obese"
    )

    # BMR — Mifflin-St Jeor formula
    if gender.lower() == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    multipliers = {
        "sedentary":   1.2,
        "light":       1.375,
        "moderate":    1.55,
        "active":      1.725,
        "very_active": 1.9,
    }
    tdee = bmr * multipliers.get(activity_level, 1.55)

    calorie_adjustments = {
        "weight_loss":  -500,
        "muscle_gain":  +300,
        "endurance":    +100,
        "maintenance":  0,
        "flexibility":  0,
    }
    target_calories = round(tdee + calorie_adjustments.get(goal, 0))

    if goal == "muscle_gain":
        protein_g = round(weight_kg * 2.2)
        fat_g     = round(target_calories * 0.25 / 9)
        carb_g    = round((target_calories - protein_g * 4 - fat_g * 9) / 4)
    elif goal == "weight_loss":
        protein_g = round(weight_kg * 2.0)
        fat_g     = round(target_calories * 0.30 / 9)
        carb_g    = round((target_calories - protein_g * 4 - fat_g * 9) / 4)
    else:
        protein_g = round(weight_kg * 1.6)
        fat_g     = round(target_calories * 0.28 / 9)
        carb_g    = round((target_calories - protein_g * 4 - fat_g * 9) / 4)

    return {
        "bmi":             bmi,
        "bmi_category":    bmi_category,
        "bmr":             round(bmr),
        "tdee":            round(tdee),
        "target_calories": target_calories,
        "protein_g":       protein_g,
        "carbs_g":         max(carb_g, 50),
        "fat_g":           fat_g,
    }


# ── Workout plan system prompt ─────────────────────────────────
WORKOUT_SYSTEM = """You are an elite certified personal trainer (CSCS, NASM) with 15 years of experience.
Create a structured 4-week progressive workout plan.
Return ONLY valid JSON — no markdown, no extra text, no explanation outside the JSON.

JSON structure:
{
  "plan_name": "Descriptive plan name",
  "overview": "2-3 sentence overview of the plan philosophy",
  "weeks": [
    {
      "week": 1,
      "theme": "Foundation / Progressive Overload / etc.",
      "days": [
        {
          "day": "Monday",
          "focus": "Push / Pull / Legs / Full Body / Rest / Cardio",
          "duration_minutes": 45,
          "warmup": "3-5 minute warmup description",
          "exercises": [
            {
              "name": "Exercise name",
              "sets": 3,
              "reps": "8-12",
              "rest_seconds": 60,
              "notes": "Form tip or modification"
            }
          ],
          "cooldown": "3-5 minute cooldown description"
        }
      ]
    }
  ],
  "progression_notes": "How to progress each week",
  "safety_tips": ["tip1", "tip2", "tip3"]
}"""


def generate_workout_plan(user_profile: dict, stats: dict) -> dict:
    """
    Generate a 4-week workout plan using Groq + Llama 3.3 70B.

    Groq change: client.chat.completions.create() is identical to OpenAI.
    Only the model name and API key differ.
    """
    prompt = f"""Create a 4-week workout plan for this person:

AGE: {user_profile['age']} years
GENDER: {user_profile['gender']}
WEIGHT: {user_profile['weight_kg']} kg  |  HEIGHT: {user_profile['height_cm']} cm
BMI: {stats['bmi']} ({stats['bmi_category']})
GOAL: {GOALS.get(user_profile['goal'], user_profile['goal'])}
EXPERIENCE LEVEL: {user_profile['experience']}
AVAILABLE EQUIPMENT: {user_profile['equipment']}
WORKOUT DAYS PER WEEK: {user_profile['days_per_week']}
SESSION DURATION: {user_profile['session_minutes']} minutes
INJURIES / LIMITATIONS: {user_profile.get('injuries', 'None')}

Create a smart, progressive 4-week plan. Week 1 is lighter to build habit,
weeks 2-4 progressively increase intensity. Return the full JSON plan."""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        # ── Groq JSON mode ─────────────────────────────────────
        # Same as OpenAI: forces valid JSON output every time.
        # Supported on llama-3.3-70b-versatile and mixtral-8x7b.
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": WORKOUT_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.4,
        # NOTE: Groq has a per-model token limit.
        # llama-3.3-70b-versatile supports up to 32,768 tokens.
        # We cap at 4000 for a 4-week plan — works comfortably.
        max_tokens=4000,
    )
    return json.loads(response.choices[0].message.content)


# ── Meal plan system prompt ────────────────────────────────────
MEAL_SYSTEM = """You are a registered dietitian and sports nutritionist.
Create a practical 7-day meal plan.
Return ONLY valid JSON — no markdown, no extra text.

JSON structure:
{
  "meal_plan_name": "Descriptive name",
  "nutrition_overview": "2-3 sentence overview",
  "daily_targets": {
    "calories": 2000,
    "protein_g": 150,
    "carbs_g": 200,
    "fat_g": 65
  },
  "days": [
    {
      "day": "Monday",
      "meals": [
        {
          "meal": "Breakfast",
          "time": "7:00 AM",
          "name": "Meal name",
          "ingredients": ["ingredient 1", "ingredient 2"],
          "calories": 450,
          "protein_g": 35,
          "carbs_g": 40,
          "fat_g": 12,
          "prep_minutes": 10,
          "instructions": "Brief preparation instructions"
        }
      ],
      "daily_totals": {
        "calories": 2000, "protein_g": 150, "carbs_g": 200, "fat_g": 65
      }
    }
  ],
  "meal_prep_tips": ["tip1", "tip2"],
  "hydration_guide": "Daily water intake recommendation",
  "supplement_suggestions": ["optional supplement suggestions"]
}"""


def generate_meal_plan(user_profile: dict, stats: dict) -> dict:
    """Generate a 7-day meal plan using Groq + Llama 3.3 70B."""
    prompt = f"""Create a 7-day meal plan for this person:

GOAL: {GOALS.get(user_profile['goal'], user_profile['goal'])}
DAILY CALORIES TARGET: {stats['target_calories']} kcal
PROTEIN TARGET: {stats['protein_g']}g
CARBS TARGET: {stats['carbs_g']}g
FAT TARGET: {stats['fat_g']}g
DIETARY RESTRICTIONS: {user_profile.get('diet', 'No restrictions')}
FOOD DISLIKES: {user_profile.get('dislikes', 'None')}
COOKING SKILL: {user_profile.get('cooking_skill', 'Intermediate')}
BUDGET: {user_profile.get('budget', 'Moderate')}

Include 3 main meals + 2 snacks per day.
Keep meals practical, delicious, and easy to prep.
Return the full 7-day JSON meal plan."""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": MEAL_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.4,
        max_tokens=4000,
    )
    return json.loads(response.choices[0].message.content)


# ── Shopping list generator ────────────────────────────────────
def generate_shopping_list(meal_plan: dict) -> dict:
    """
    Collect all meal ingredients and ask Groq to deduplicate,
    combine quantities, and organize by category.
    """
    all_ingredients = []
    for day in meal_plan.get("days", []):
        for meal in day.get("meals", []):
            all_ingredients.extend(meal.get("ingredients", []))

    prompt = f"""Organize these ingredients into a categorized weekly shopping list.
Remove duplicates, combine quantities where possible.

INGREDIENTS:
{chr(10).join(all_ingredients)}

Return ONLY valid JSON:
{{
  "shopping_list": {{
    "Produce": ["item with quantity"],
    "Proteins": ["item with quantity"],
    "Dairy & Eggs": ["item with quantity"],
    "Grains & Carbs": ["item with quantity"],
    "Pantry & Spices": ["item with quantity"],
    "Frozen": ["item with quantity"],
    "Other": ["item with quantity"]
  }},
  "estimated_weekly_cost": "$XX - $XX",
  "meal_prep_order": ["Step 1: prep this first", "Step 2: ..."]
}}"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=1500,
    )
    return json.loads(response.choices[0].message.content)
