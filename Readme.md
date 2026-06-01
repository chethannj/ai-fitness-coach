# 🏋️ AI Personal Trainer

> Generate personalized workout plans, meal plans, shopping lists, calorie targets, macros, and downloadable PDFs using AI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red)
![AI](https://img.shields.io/badge/AI-Llama%203.3-orange)

## 🚀 Features

✅ Personalized 4-Week Workout Plans

✅ AI Generated 7-Day Meal Plans

✅ Automatic Shopping Lists

✅ BMI, BMR & TDEE Calculations

✅ Macro Tracking (Protein, Carbs, Fat)

✅ PDF Export

✅ Equipment-Based Workouts

✅ Goal-Based Fitness Recommendations

---

## 📸 Demo

### User Inputs

* Age
* Weight
* Height
* Gender
* Fitness Goal
* Experience Level
* Equipment Availability
* Diet Preferences

### AI Outputs

* 4 Week Workout Plan
* 7 Day Meal Plan
* Shopping List
* Nutrition Targets
* Downloadable PDF Report

---

## 🏗️ Architecture

```text
User Input
    │
    ▼
Stats Calculator
(BMI • BMR • TDEE)
    │
    ▼
AI Workout Generator
    │
    ▼
AI Meal Generator
    │
    ▼
Shopping List Generator
    │
    ▼
PDF Export
```

---

## 🛠️ Tech Stack

### Frontend

* Streamlit

### Backend

* FastAPI

### AI

* Llama 3.3
* Groq API

### PDF Generation

* ReportLab

### Language

* Python

---

## 📂 Project Structure

```bash
project/
│
├── main.py
├── planner.py
├── exporter.py
├── ui.py
│
├── requirements.txt
├── README.md
└── .env
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/ai-personal-trainer.git

cd ai-personal-trainer
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a .env file:

```env
GROQ_API_KEY=your_api_key
```

---

## ▶️ Run Backend

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

API Docs:

```text
http://localhost:8000/docs
```

---

## ▶️ Run Frontend

```bash
streamlit run ui.py
```

Frontend URL:

```text
http://localhost:8501
```

---

## 📄 Example Output

### Workout Plan

* Day 1: Push
* Day 2: Pull
* Day 3: Legs
* Day 4: Rest

### Nutrition Targets

* Calories: 2500 kcal
* Protein: 160g
* Carbs: 250g
* Fat: 70g

---

## 🎥 YouTube Demo

Watch the full project walkthrough:

https://youtube.com/@CHETHANAICHRONICLES

---

## 🔮 Future Improvements

* Progress Tracking
* User Authentication
* Mobile App
* Exercise Videos
* AI Coach Chatbot
* Workout History
* Calendar Integration

---

## ⭐ Support

If you found this project useful, please consider giving it a star ⭐

It helps more developers discover the project.



Copyright (c) CHethanAI CHronicles 2026
