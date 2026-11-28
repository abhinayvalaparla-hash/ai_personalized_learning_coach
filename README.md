# AI Personalized Learning Coach 🎓

An AI-powered personalized learning platform that helps students create customized study plans, practice quizzes, identify weak areas, and track their learning progress.

## 🚀 Project Overview

The AI Personalized Learning Coach uses Google's Gemini AI to generate personalized day-wise study plans and topic-based quizzes according to each student's learning goals, current knowledge level, and available study time.

It also tracks quiz performance and recommends topics for revision or further learning.

## ✨ Features

- **Personalized Study Plans:** Generate day-wise learning plans using Gemini AI.
- **AI-Based MCQ Generation:** Generate 5 multiple-choice questions for each selected topic.
- **Automatic Quiz Evaluation:** Evaluate answers and calculate scores.
- **Weak Topic Identification:** Identify topics where students need improvement.
- **Learning Recommendations:** Suggest revision topics and the next topic to study.
- **Progress Dashboard:** Track completed topics, pending topics, quiz scores, and learning progress.
- **SQLite Database:** Store learner profiles, study plans, topics, and quiz attempts.
- **Error Handling:** Handle invalid inputs, AI response errors, and database errors.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | User interface |
| Google Gemini API | AI-powered content generation |
| SQLite | Database |
| python-dotenv | Environment variable management |
| google-genai | Gemini API integration |

## 📁 Project Structure

```text
AI-Personalized-Learning-Coach/
│
├── app.py
├── ai_service.py
├── learning_plan.py
├── quiz_manager.py
├── database.py
│
├── requirements.txt
├── .env
├── .env.example
