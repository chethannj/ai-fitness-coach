"""
ui.py — Streamlit frontend for AI Workout & Meal Plan Generator (Groq edition).
Run with: python -m streamlit run ui.py

Changes from OpenAI version:
  - Shows Groq model badge + provider in the header
  - Shows latency comparison note (Groq is ~3–5x faster)
  - All logic identical — only the planner.py underneath changed
"""

import streamlit as st
from planner  import (calculate_stats, generate_workout_plan,
                       generate_meal_plan, generate_shopping_list,
                       GOALS, EXPERIENCE_LEVELS, EQUIPMENT_OPTIONS,
                       DIET_OPTIONS, GROQ_MODEL)
from exporter import export_fitness_pdf
import time

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Fitness Planner — Groq",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state ──────────────────────────────────────────────
for key in ["stats", "workout_plan", "meal_plan",
            "shopping_list", "pdf_bytes", "done",
            "profile", "gen_time"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ── Header ─────────────────────────────────────────────────────
col_title, col_badge = st.columns([3, 1])
with col_title:
    st.title("🏋️ AI Workout & Meal Plan Generator")
    st.markdown("Get a **4-week workout plan + 7-day meal plan + shopping list** — in one click.")
with col_badge:
    st.markdown("<br>", unsafe_allow_html=True)
    

st.divider()

# ── Sidebar — user inputs ──────────────────────────────────────
with st.sidebar:
    st.header("👤 Your Profile")

    name   = st.text_input("Your Name", value="Alex")
    age    = st.slider("Age", 16, 75, 28)
    gender = st.radio("Gender", ["Male", "Female"], horizontal=True)

    col1, col2 = st.columns(2)
    with col1:
        weight = st.number_input("Weight (kg)", 40.0, 200.0, 75.0, step=0.5)
    with col2:
        height = st.number_input("Height (cm)", 140.0, 220.0, 175.0, step=0.5)

    st.divider()
    st.subheader("🎯 Goals & Training")

    goal         = st.selectbox("Primary Goal", list(GOALS.keys()),
                                format_func=lambda k: GOALS[k])
    experience   = st.selectbox("Experience Level", EXPERIENCE_LEVELS)
    equipment    = st.selectbox("Available Equipment", EQUIPMENT_OPTIONS)

    col3, col4 = st.columns(2)
    with col3:
        days_per_week = st.slider("Days/Week", 1, 7, 4)
    with col4:
        session_mins  = st.slider("Min/Session", 15, 120, 45, step=5)

    activity = st.select_slider(
        "Activity Level",
        options=["sedentary", "light", "moderate", "active", "very_active"],
        value="moderate",
    )
    injuries = st.text_input("Injuries / Limitations", placeholder="e.g. bad knees")

    st.divider()
    st.subheader("🥗 Nutrition")

    diet          = st.selectbox("Dietary Restrictions", DIET_OPTIONS)
    dislikes      = st.text_input("Foods you dislike", placeholder="e.g. broccoli, fish")
    cooking_skill = st.select_slider("Cooking Skill",
                                     ["Beginner", "Intermediate", "Advanced"],
                                     value="Intermediate")
    budget        = st.select_slider("Weekly Food Budget",
                                     ["Tight", "Moderate", "Generous"],
                                     value="Moderate")

    st.divider()

    # Groq model selector (bonus feature)
    st.caption("🔧 Advanced")
    selected_model = st.selectbox(
        "Groq Model",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma2-9b-it",
        ],
        index=0,
        help="llama-3.3-70b = best quality · llama-3.1-8b = fastest",
    )

    generate_btn = st.button("🚀 Generate My Plan", type="primary",
                             use_container_width=True)

# ── Live stats preview (instant — no API) ─────────────────────
stats_preview = calculate_stats(age, weight, height, gender.lower(), goal, activity)
st.subheader("📊 Your Stats")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("BMI",            f"{stats_preview['bmi']}",              stats_preview['bmi_category'])
c2.metric("Daily Calories", f"{stats_preview['target_calories']} kcal")
c3.metric("Protein",        f"{stats_preview['protein_g']}g")
c4.metric("Carbs",          f"{stats_preview['carbs_g']}g")
c5.metric("Fat",            f"{stats_preview['fat_g']}g")
st.divider()

# ── Generate plan ──────────────────────────────────────────────
if generate_btn:
    # Allow runtime model override from the sidebar selector
    import planner as _planner
    _planner.GROQ_MODEL = selected_model

    profile = {
        "name": name, "age": age, "gender": gender.lower(),
        "weight_kg": weight, "height_cm": height,
        "goal": goal, "experience": experience, "equipment": equipment,
        "days_per_week": days_per_week, "session_minutes": session_mins,
        "activity_level": activity, "diet": diet, "dislikes": dislikes,
        "cooking_skill": cooking_skill, "budget": budget,
        "injuries": injuries or "None",
    }

    t_start = time.perf_counter()

    with st.spinner(f"🏋️ [{selected_model}] Building your workout plan..."):
        workout_plan = generate_workout_plan(profile, stats_preview)

    with st.spinner(f"🥗 [{selected_model}] Building your meal plan..."):
        meal_plan = generate_meal_plan(profile, stats_preview)

    with st.spinner(f"🛒 [{selected_model}] Building your shopping list..."):
        shopping_list = generate_shopping_list(meal_plan)

    with st.spinner("📄 Generating your PDF..."):
        pdf_bytes = export_fitness_pdf(
            profile, stats_preview, workout_plan, meal_plan, shopping_list
        )

    gen_time = round(time.perf_counter() - t_start, 1)

    # Save to session state
    st.session_state.workout_plan  = workout_plan
    st.session_state.meal_plan     = meal_plan
    st.session_state.shopping_list = shopping_list
    st.session_state.pdf_bytes     = pdf_bytes
    st.session_state.profile       = profile
    st.session_state.gen_time      = gen_time
    st.session_state.done          = True

# ── Show results ───────────────────────────────────────────────
if st.session_state.done:
    workout_plan  = st.session_state.workout_plan
    meal_plan     = st.session_state.meal_plan
    shopping_list = st.session_state.shopping_list
    profile       = st.session_state.profile
    gen_time      = st.session_state.gen_time

    st.success(
        f"✅ {profile['name']}'s plan is ready! "
        f"Generated in **{gen_time}s** using `{selected_model}` on Groq 🚀"
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "💪 Workout Plan", "🥗 Meal Plan",
        "🛒 Shopping List", "📥 Download PDF",
    ])

    # ── Workout tab ────────────────────────────────────────────
    with tab1:
        st.subheader(workout_plan.get("plan_name", "Your Workout Plan"))
        st.info(workout_plan.get("overview", ""))
        if workout_plan.get("progression_notes"):
            st.markdown(f"**📈 Progression:** {workout_plan['progression_notes']}")
        for week in workout_plan.get("weeks", []):
            st.markdown(f"### Week {week['week']} — {week.get('theme', '')}")
            for day in week.get("days", []):
                focus = day.get("focus", "")
                emoji = {"Push":"🔴","Pull":"🔵","Legs":"🟢","Rest":"⚪",
                         "Cardio":"🟠","Full Body":"🟣","Core":"🟡"}.get(focus, "⚫")
                with st.expander(f"{emoji} {day.get('day','')} — {focus} ({day.get('duration_minutes','')} min)"):
                    if focus == "Rest":
                        st.write("🛌 Rest day. Light stretching or walking recommended.")
                        continue
                    if day.get("warmup"):
                        st.markdown(f"**🔥 Warm-up:** {day['warmup']}")
                    exs = day.get("exercises", [])
                    if exs:
                        import pandas as pd
                        df = pd.DataFrame([{
                            "Exercise": e.get("name", ""),
                            "Sets":     e.get("sets", ""),
                            "Reps":     e.get("reps", ""),
                            "Rest":     f"{e.get('rest_seconds', 60)}s",
                            "Notes":    e.get("notes", ""),
                        } for e in exs])
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    if day.get("cooldown"):
                        st.markdown(f"**🧘 Cool-down:** {day['cooldown']}")

    # ── Meal plan tab ──────────────────────────────────────────
    with tab2:
        st.subheader(meal_plan.get("meal_plan_name", "Your Meal Plan"))
        st.info(meal_plan.get("nutrition_overview", ""))
        daily = meal_plan.get("daily_targets", {})
        if daily:
            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Daily Calories", f"{daily.get('calories', '?')} kcal")
            mc2.metric("Protein",        f"{daily.get('protein_g', '?')}g")
            mc3.metric("Carbs",          f"{daily.get('carbs_g', '?')}g")
            mc4.metric("Fat",            f"{daily.get('fat_g', '?')}g")
        for day in meal_plan.get("days", []):
            with st.expander(f"📅 {day.get('day', '')}"):
                for meal in day.get("meals", []):
                    st.markdown(f"**{meal.get('meal','')} ({meal.get('time','')}) — {meal.get('name','')}**")
                    sc1, sc2, sc3, sc4 = st.columns(4)
                    sc1.caption(f"🔥 {meal.get('calories','?')} kcal")
                    sc2.caption(f"🥩 {meal.get('protein_g','?')}g protein")
                    sc3.caption(f"🍞 {meal.get('carbs_g','?')}g carbs")
                    sc4.caption(f"⏱️ {meal.get('prep_minutes','?')} min prep")
                    if meal.get("ingredients"):
                        st.markdown("*" + ", ".join(meal["ingredients"]) + "*")
                    st.divider()
                totals = day.get("daily_totals", {})
                if totals:
                    st.success(
                        f"Day Total → {totals.get('calories','?')} kcal | "
                        f"P: {totals.get('protein_g','?')}g | "
                        f"C: {totals.get('carbs_g','?')}g | "
                        f"F: {totals.get('fat_g','?')}g"
                    )

    # ── Shopping tab ───────────────────────────────────────────
    with tab3:
        st.subheader("🛒 Weekly Shopping List")
        if shopping_list.get("estimated_weekly_cost"):
            st.info(f"💰 Estimated Weekly Cost: {shopping_list['estimated_weekly_cost']}")
        shop = shopping_list.get("shopping_list", {})
        cat_icons = {
            "Produce": "🥦", "Proteins": "🥩", "Dairy & Eggs": "🥛",
            "Grains & Carbs": "🍞", "Pantry & Spices": "🧂",
            "Frozen": "🧊", "Other": "🛍️",
        }
        cols = st.columns(2)
        for i, (cat, items) in enumerate(shop.items()):
            with cols[i % 2]:
                st.markdown(f"**{cat_icons.get(cat, '📦')} {cat}**")
                for item in items:
                    st.checkbox(item, key=f"shop_{cat}_{item}")
        if shopping_list.get("meal_prep_order"):
            st.markdown("---")
            st.markdown("**📋 Meal Prep Order:**")
            for step in shopping_list["meal_prep_order"]:
                st.markdown(f"→ {step}")

    # ── PDF download tab ───────────────────────────────────────
    with tab4:
        st.subheader("📥 Download Your Complete Fitness Plan")
        st.markdown("""
Your PDF includes:
- ✅ Full **4-week workout plan** with exercise tables
- ✅ **7-day meal plan** with per-meal macros
- ✅ **Weekly shopping list** with cost estimate
- ✅ BMI, calorie targets & macro breakdown
        """)
        fname = f"{profile['name'].replace(' ', '_')}_fitness_plan_groq.pdf"
        # ✅ FIX: download_button at TOP LEVEL — never inside st.button
        st.download_button(
            label     = f"⬇️ Download {fname}",
            data      = st.session_state.pdf_bytes,
            file_name = fname,
            mime      = "application/pdf",
            type      = "primary",
        )
        st.caption(
            f"⚠️ AI-generated by `{selected_model}` via Groq. "
            "Consult a healthcare professional before starting any new program."
        )
