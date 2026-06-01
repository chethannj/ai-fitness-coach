"""
exporter.py — Export workout plan, meal plan, and shopping list as a
              beautifully formatted PDF using ReportLab.
Part of the AI Workout & Meal Plan Generator project.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    Table, TableStyle, PageBreak
)
import io
from datetime import datetime


# ── Color palette ──────────────────────────────────────────────
DARK       = colors.HexColor("#1a1a2e")
GREEN      = colors.HexColor("#2d6a4f")
GREEN_LIGHT= colors.HexColor("#d4edda")
ORANGE     = colors.HexColor("#e67e22")
ORANGE_LIGHT=colors.HexColor("#fdebd0")
BLUE       = colors.HexColor("#2471a3")
BLUE_LIGHT = colors.HexColor("#d6eaf8")
PURPLE     = colors.HexColor("#7d3c98")
GRAY       = colors.HexColor("#555555")
LIGHTGRAY  = colors.HexColor("#f4f4f4")
RED        = colors.HexColor("#c0392b")

FOCUS_COLORS = {
    "Push":       colors.HexColor("#e74c3c"),
    "Pull":       colors.HexColor("#2980b9"),
    "Legs":       colors.HexColor("#27ae60"),
    "Full Body":  colors.HexColor("#8e44ad"),
    "Cardio":     colors.HexColor("#e67e22"),
    "Rest":       colors.HexColor("#95a5a6"),
    "Core":       colors.HexColor("#f39c12"),
}


def styles():
    return {
        "h1": ParagraphStyle("H1", fontSize=24, fontName="Helvetica-Bold",
                             textColor=DARK, spaceAfter=6),
        "h2": ParagraphStyle("H2", fontSize=16, fontName="Helvetica-Bold",
                             textColor=DARK, spaceBefore=14, spaceAfter=6),
        "h3": ParagraphStyle("H3", fontSize=13, fontName="Helvetica-Bold",
                             textColor=GREEN, spaceBefore=10, spaceAfter=4),
        "h4": ParagraphStyle("H4", fontSize=11, fontName="Helvetica-Bold",
                             textColor=DARK, spaceBefore=6, spaceAfter=3),
        "body": ParagraphStyle("Body", fontSize=10, fontName="Helvetica",
                               textColor=colors.black, spaceAfter=4, leading=15),
        "small": ParagraphStyle("Small", fontSize=9, fontName="Helvetica",
                                textColor=GRAY, spaceAfter=3, leading=13),
        "bullet": ParagraphStyle("Bullet", fontSize=10, fontName="Helvetica",
                                 textColor=colors.black, leftIndent=14,
                                 spaceAfter=3, leading=14),
        "sub": ParagraphStyle("Sub", fontSize=11, fontName="Helvetica",
                              textColor=GRAY, spaceAfter=16),
        "tip": ParagraphStyle("Tip", fontSize=10, fontName="Helvetica-Oblique",
                              textColor=GREEN, leftIndent=10, spaceAfter=3),
        "meal_name": ParagraphStyle("MealName", fontSize=11, fontName="Helvetica-Bold",
                                    textColor=ORANGE, spaceAfter=2),
        "stat_label": ParagraphStyle("StatLabel", fontSize=9, fontName="Helvetica",
                                     textColor=GRAY, spaceAfter=1),
        "stat_val": ParagraphStyle("StatVal", fontSize=14, fontName="Helvetica-Bold",
                                   textColor=DARK, spaceAfter=6),
    }


def _hr(color=None, thickness=1):
    return HRFlowable(width="100%", thickness=thickness,
                      color=color or DARK, spaceAfter=8)


def _stats_table(stats: dict, user: dict):
    """Render a 2-row stats summary table."""
    data = [
        ["BMI", "Category", "BMR", "Daily Calories", "Protein", "Carbs", "Fat"],
        [
            str(stats["bmi"]),
            stats["bmi_category"],
            f"{stats['bmr']} kcal",
            f"{stats['target_calories']} kcal",
            f"{stats['protein_g']}g",
            f"{stats['carbs_g']}g",
            f"{stats['fat_g']}g",
        ]
    ]
    t = Table(data, colWidths=[45, 70, 55, 70, 45, 40, 40])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 8),
        ("FONTSIZE",     (0, 1), (-1, 1), 10),
        ("FONTNAME",     (0, 1), (-1, 1), "Helvetica-Bold"),
        ("TEXTCOLOR",    (0, 1), (-1, 1), DARK),
        ("BACKGROUND",   (0, 1), (-1, 1), LIGHTGRAY),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("BACKGROUND",   (3, 1), (3, 1), GREEN_LIGHT),  # highlight calories
        ("TEXTCOLOR",    (3, 1), (3, 1), GREEN),
    ]))
    return t


def export_fitness_pdf(
    user_profile: dict,
    stats: dict,
    workout_plan: dict,
    meal_plan: dict,
    shopping_list: dict,
) -> bytes:
    """
    Generate a complete, beautifully formatted fitness PDF.

    Sections:
      1. Cover page — user profile + stats
      2. 4-Week Workout Plan (week by week)
      3. 7-Day Meal Plan
      4. Weekly Shopping List

    Returns:
        PDF as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=15*mm, bottomMargin=15*mm,
        leftMargin=20*mm, rightMargin=20*mm
    )
    S = styles()
    story = []

    name = user_profile.get("name", "Your")

    # ══════════════════════════════════════════════════════════
    # SECTION 1 — COVER / PROFILE
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph(f"🏋️ {name}'s AI Fitness Plan", S["h1"]))
    story.append(Paragraph(
        f"Generated {datetime.now().strftime('%B %d, %Y')}  ·  "
        f"Goal: {workout_plan.get('plan_name', '')}",
        S["sub"]
    ))
    story.append(_hr(thickness=2))

    # User profile summary
    story.append(Paragraph("Your Profile", S["h2"]))
    profile_data = [
        ["Age", "Gender", "Weight", "Height", "Experience", "Days/Week"],
        [
            f"{user_profile['age']} yrs",
            user_profile['gender'].title(),
            f"{user_profile['weight_kg']} kg",
            f"{user_profile['height_cm']} cm",
            user_profile['experience'],
            f"{user_profile['days_per_week']} days",
        ]
    ]
    pt = Table(profile_data, colWidths=[50, 55, 55, 55, 80, 60])
    pt.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("BACKGROUND",   (0, 1), (-1, 1), BLUE_LIGHT),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.lightgrey),
    ]))
    story.append(pt)
    story.append(Spacer(1, 10))

    # Stats summary
    story.append(Paragraph("Your Stats & Daily Targets", S["h2"]))
    story.append(_stats_table(stats, user_profile))
    story.append(Spacer(1, 6))

    # Plan overview
    if workout_plan.get("overview"):
        story.append(Paragraph("Plan Overview", S["h3"]))
        story.append(Paragraph(workout_plan["overview"], S["body"]))

    if workout_plan.get("progression_notes"):
        story.append(Paragraph("Progression Strategy", S["h3"]))
        story.append(Paragraph(workout_plan["progression_notes"], S["body"]))

    if workout_plan.get("safety_tips"):
        story.append(Paragraph("Safety Tips", S["h3"]))
        for tip in workout_plan["safety_tips"]:
            story.append(Paragraph(f"• {tip}", S["bullet"]))

    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════
    # SECTION 2 — 4-WEEK WORKOUT PLAN
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("💪 4-Week Workout Plan", S["h1"]))
    story.append(_hr(thickness=2))

    for week in workout_plan.get("weeks", []):
        wnum = week.get("week", "?")
        theme = week.get("theme", "")
        story.append(Paragraph(f"Week {wnum} — {theme}", S["h2"]))
        story.append(_hr(color=GREEN, thickness=0.8))

        for day in week.get("days", []):
            day_name = day.get("day", "")
            focus    = day.get("focus", "")
            duration = day.get("duration_minutes", "")
            fc       = FOCUS_COLORS.get(focus, GRAY)

            # Day header
            day_header = Table(
                [[f"{day_name}", f"{focus}", f"{duration} min"]],
                colWidths=[100, 200, 65]
            )
            day_header.setStyle(TableStyle([
                ("BACKGROUND",   (0, 0), (0, 0), DARK),
                ("BACKGROUND",   (1, 0), (1, 0), fc),
                ("BACKGROUND",   (2, 0), (2, 0), LIGHTGRAY),
                ("TEXTCOLOR",    (0, 0), (1, 0), colors.white),
                ("TEXTCOLOR",    (2, 0), (2, 0), GRAY),
                ("FONTNAME",     (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE",     (0, 0), (-1, -1), 10),
                ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
                ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING",   (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
            ]))
            story.append(day_header)

            if focus == "Rest":
                story.append(Paragraph(
                    "Active recovery day. Light stretching, walking, or complete rest.",
                    S["small"]
                ))
                story.append(Spacer(1, 6))
                continue

            # Warmup
            if day.get("warmup"):
                story.append(Paragraph(f"Warm-up: {day['warmup']}", S["tip"]))

            # Exercises table
            exercises = day.get("exercises", [])
            if exercises:
                ex_data = [["Exercise", "Sets", "Reps", "Rest", "Notes"]]
                for ex in exercises:
                    ex_data.append([
                        ex.get("name", ""),
                        str(ex.get("sets", "")),
                        str(ex.get("reps", "")),
                        f"{ex.get('rest_seconds', 60)}s",
                        ex.get("notes", ""),
                    ])
                ex_table = Table(ex_data, colWidths=[130, 30, 45, 35, 125])
                ex_table.setStyle(TableStyle([
                    ("BACKGROUND",    (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                    ("TEXTCOLOR",     (0, 0), (-1, 0), colors.white),
                    ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE",      (0, 0), (-1, -1), 8),
                    ("ROWBACKGROUNDS",(0, 1), (-1, -1),
                     [colors.white, LIGHTGRAY]),
                    ("GRID",          (0, 0), (-1, -1), 0.3, colors.lightgrey),
                    ("ALIGN",         (1, 0), (3, -1), "CENTER"),
                    ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING",    (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(ex_table)

            if day.get("cooldown"):
                story.append(Paragraph(f"Cool-down: {day['cooldown']}", S["tip"]))
            story.append(Spacer(1, 8))

        story.append(PageBreak())

    # ══════════════════════════════════════════════════════════
    # SECTION 3 — 7-DAY MEAL PLAN
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("🥗 7-Day Meal Plan", S["h1"]))
    story.append(Paragraph(
        meal_plan.get("nutrition_overview", ""),
        S["sub"]
    ))
    story.append(_hr(thickness=2))

    # Daily targets box
    daily = meal_plan.get("daily_targets", {})
    if daily:
        targets_data = [
            ["Daily Calories", "Protein", "Carbohydrates", "Fat"],
            [
                f"{daily.get('calories', stats['target_calories'])} kcal",
                f"{daily.get('protein_g', stats['protein_g'])}g",
                f"{daily.get('carbs_g', stats['carbs_g'])}g",
                f"{daily.get('fat_g', stats['fat_g'])}g",
            ]
        ]
        tt = Table(targets_data, colWidths=[115, 80, 100, 70])
        tt.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, 0), ORANGE),
            ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
            ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",     (0, 0), (-1, -1), 10),
            ("FONTNAME",     (0, 1), (-1, 1), "Helvetica-Bold"),
            ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
            ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",   (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
            ("BACKGROUND",   (0, 1), (-1, 1), ORANGE_LIGHT),
            ("GRID",         (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ]))
        story.append(tt)
        story.append(Spacer(1, 10))

    for day in meal_plan.get("days", []):
        story.append(Paragraph(day.get("day", ""), S["h3"]))
        story.append(_hr(color=ORANGE, thickness=0.5))

        for meal in day.get("meals", []):
            meal_label = meal.get("meal", "")
            meal_time  = meal.get("time", "")
            meal_nm    = meal.get("name", "")
            cal        = meal.get("calories", "")
            prot       = meal.get("protein_g", "")
            prep       = meal.get("prep_minutes", "")

            story.append(Paragraph(
                f"{meal_label} ({meal_time}) — {meal_nm}",
                S["meal_name"]
            ))
            story.append(Paragraph(
                f"Calories: {cal} kcal  ·  Protein: {prot}g  ·  Prep: {prep} min",
                S["small"]
            ))

            ingredients = meal.get("ingredients", [])
            if ingredients:
                story.append(Paragraph(
                    "Ingredients: " + ", ".join(ingredients),
                    S["small"]
                ))

            if meal.get("instructions"):
                story.append(Paragraph(meal["instructions"], S["body"]))

            story.append(Spacer(1, 4))

        # Daily totals
        totals = day.get("daily_totals", {})
        if totals:
            story.append(Paragraph(
                f"Day Total → {totals.get('calories', '?')} kcal  |  "
                f"P: {totals.get('protein_g', '?')}g  |  "
                f"C: {totals.get('carbs_g', '?')}g  |  "
                f"F: {totals.get('fat_g', '?')}g",
                S["tip"]
            ))
        story.append(Spacer(1, 8))

    # Hydration + supplements
    if meal_plan.get("hydration_guide"):
        story.append(Paragraph("💧 Hydration", S["h3"]))
        story.append(Paragraph(meal_plan["hydration_guide"], S["body"]))

    if meal_plan.get("supplement_suggestions"):
        story.append(Paragraph("💊 Optional Supplements", S["h3"]))
        for s in meal_plan["supplement_suggestions"]:
            story.append(Paragraph(f"• {s}", S["bullet"]))

    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════
    # SECTION 4 — SHOPPING LIST
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("🛒 Weekly Shopping List", S["h1"]))
    story.append(_hr(thickness=2))

    shop = shopping_list.get("shopping_list", {})
    cat_colors = {
        "Produce":        GREEN,
        "Proteins":       RED,
        "Dairy & Eggs":   BLUE,
        "Grains & Carbs": ORANGE,
        "Pantry & Spices":PURPLE,
        "Frozen":         colors.HexColor("#2980b9"),
        "Other":          GRAY,
    }

    # Two-column layout for shopping list
    categories = list(shop.items())
    half = (len(categories) + 1) // 2
    left_cats  = categories[:half]
    right_cats = categories[half:]

    def render_category(cat_name, items):
        """Render one shopping category."""
        col_story = []
        c = cat_colors.get(cat_name, GRAY)
        col_story.append(Paragraph(cat_name, ParagraphStyle(
            "CatHead", fontSize=10, fontName="Helvetica-Bold",
            textColor=c, spaceAfter=3
        )))
        for item in items:
            col_story.append(Paragraph(f"☐  {item}", ParagraphStyle(
                "ShopItem", fontSize=9, fontName="Helvetica",
                textColor=colors.black, leftIndent=8, spaceAfter=2
            )))
        return col_story

    # Render side by side using a table
    left_content  = []
    right_content = []
    for cat, items in left_cats:
        left_content.extend(render_category(cat, items))
        left_content.append(Spacer(1, 6))
    for cat, items in right_cats:
        right_content.extend(render_category(cat, items))
        right_content.append(Spacer(1, 6))

    # Flatten into simple paragraphs (can't nest flowables in table easily)
    for cat, items in shop.items():
        story.append(Paragraph(cat, ParagraphStyle(
            "CatH", fontSize=11, fontName="Helvetica-Bold",
            textColor=cat_colors.get(cat, GRAY), spaceBefore=8, spaceAfter=3
        )))
        for item in items:
            story.append(Paragraph(f"☐  {item}", ParagraphStyle(
                "SI", fontSize=10, fontName="Helvetica",
                textColor=colors.black, leftIndent=12, spaceAfter=2
            )))

    # Cost estimate + meal prep order
    if shopping_list.get("estimated_weekly_cost"):
        story.append(Spacer(1, 10))
        story.append(Paragraph(
            f"💰 Estimated Weekly Cost: {shopping_list['estimated_weekly_cost']}",
            S["h3"]
        ))

    if shopping_list.get("meal_prep_order"):
        story.append(Paragraph("📋 Meal Prep Order (Sunday)", S["h3"]))
        for step in shopping_list["meal_prep_order"]:
            story.append(Paragraph(f"• {step}", S["bullet"]))

    # ── Footer note ────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(_hr(color=colors.lightgrey))
    story.append(Paragraph(
        "⚠️ This plan is AI-generated for informational purposes. "
        "Consult a healthcare professional before starting any new exercise or diet program.",
        ParagraphStyle("Disclaimer", fontSize=8, fontName="Helvetica-Oblique",
                       textColor=GRAY, alignment=1)
    ))

    doc.build(story)
    return buffer.getvalue()
