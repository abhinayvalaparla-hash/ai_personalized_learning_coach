
import json
import streamlit as st

from database import (
    init_db,
    create_learner,
    get_all_learners,
    save_learning_plan,
    get_latest_plan,
    replace_topics,
    get_topics,
    update_topic_status,
    save_quiz_attempt,
    get_quiz_history,
    get_dashboard_summary
)

from ai_service import (
    generate_study_plan,
    generate_topic_quiz
)

from learning_plan import (
    validate_learning_plan,
    get_plan_summary
)

from quiz_manager import (
    validate_quiz,
    evaluate_quiz,
    identify_weak_topics,
    get_next_recommendation
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Personalized Learning Coach",
    page_icon="🎓",
    layout="wide"
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

try:
    init_db()
except Exception as error:
    st.error(f"Database initialization failed: {error}")
    st.stop()


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

if "learner_id" not in st.session_state:
    st.session_state.learner_id = None

if "current_plan" not in st.session_state:
    st.session_state.current_plan = None

if "active_quiz" not in st.session_state:
    st.session_state.active_quiz = None

if "active_quiz_topic" not in st.session_state:
    st.session_state.active_quiz_topic = None

if "quiz_result" not in st.session_state:
    st.session_state.quiz_result = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def load_saved_plan(learner_id):
    """
    Load the latest saved learning plan.
    Supports JSON string or dictionary data.
    """

    saved_plan = get_latest_plan(learner_id)

    if not saved_plan:
        return None

    if isinstance(saved_plan, dict):

        plan_data = saved_plan.get("plan_data")

        if isinstance(plan_data, str):
            try:
                return json.loads(plan_data)
            except json.JSONDecodeError:
                return None

        if isinstance(plan_data, dict):
            return plan_data

        # Handle case where the returned dictionary
        # already contains the plan fields.
        if "days" in saved_plan:
            return saved_plan

    return None


def normalize_quiz_history(history):
    """
    Convert database quiz history into the format
    expected by quiz_manager.py.
    """

    normalized = []

    for attempt in history:

        normalized.append({
            "topic_name": attempt["topic_name"],
            "score": float(
                attempt.get(
                    "score",
                    attempt.get("score_percent", 0)
                )
            )
        })

    return normalized


def get_selected_learner(learners):
    """
    Return the currently selected learner.
    """

    if not learners:
        return None

    learner_ids = [learner["id"] for learner in learners]

    if st.session_state.learner_id not in learner_ids:
        st.session_state.learner_id = learner_ids[0]

    selected_id = st.sidebar.selectbox(
        "Select Learner Profile",
        options=learner_ids,
        index=learner_ids.index(st.session_state.learner_id),
        format_func=lambda learner_id: next(
            (
                f"{learner['subject']} - {learner['goal']}"
                for learner in learners
                if learner["id"] == learner_id
            ),
            str(learner_id)
        )
    )

    st.session_state.learner_id = selected_id

    return next(
        (
            learner for learner in learners
            if learner["id"] == selected_id
        ),
        None
    )


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("🎓 AI Personalized Learning Coach")

st.write(
    "Your personal AI-powered learning assistant. "
    "Create study plans, practice quizzes, identify weak areas "
    "and track your learning progress."
)

st.divider()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🎓 Learning Coach")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Learner Setup",
        "Study Plan",
        "Practice Quiz",
        "Progress Dashboard"
    ]
)

try:
    learners = get_all_learners()
except Exception as error:
    st.error(f"Unable to load learner profiles: {error}")
    st.stop()


selected_learner = None

if learners:
    selected_learner = get_selected_learner(learners)

else:
    st.sidebar.info("Create a learner profile to get started.")


# ==========================================
# HOME PAGE
# ==========================================

if page == "Home":

    st.header("Welcome to AI Personalized Learning Coach")

    st.markdown(
        """
        This application helps students learn smarter using Artificial Intelligence.

        ### ✨ Main Features

        - 📚 Create personalized day-wise study plans
        - 🤖 Generate quizzes using Google Gemini AI
        - 📝 Evaluate quiz answers automatically
        - 🎯 Identify weak learning topics
        - 💡 Get personalized learning recommendations
        - 📊 Monitor learning progress

        ### 🚀 Getting Started

        1. Open **Learner Setup**.
        2. Create your learner profile.
        3. Generate a study plan.
        4. Practice quizzes for each topic.
        5. Monitor your progress in the dashboard.
        """
    )

    if selected_learner:

        st.success(
            f"Active learner: {selected_learner['subject']}"
        )

    else:

        st.info(
            "Please create your learner profile using Learner Setup."
        )


# ==========================================
# LEARNER SETUP PAGE
# ==========================================

elif page == "Learner Setup":

    st.header("👤 Create Learner Profile")

    st.write(
        "Enter your learning details to create a personalized study plan."
    )

    with st.form("learner_form"):

        subject = st.text_input(
            "Subject",
            placeholder="Example: Python Programming"
        )

        goal = st.text_area(
            "Learning Goal",
            placeholder="Example: I want to learn Python from beginner to advanced level."
        )

        level = st.selectbox(
            "Current Knowledge Level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ]
        )

        duration = st.number_input(
            "Study Duration (Days)",
            min_value=1,
            max_value=90,
            value=7,
            step=1
        )

        daily_time = st.number_input(
            "Daily Study Time (Minutes)",
            min_value=10,
            max_value=600,
            value=60,
            step=10
        )

        submitted = st.form_submit_button(
            "Create Learner Profile",
            use_container_width=True
        )

        if submitted:

            if not subject.strip():
                st.error("Please enter a subject.")

            elif not goal.strip():
                st.error("Please enter your learning goal.")

            else:

                try:

                    learner_id = create_learner(
                        subject=subject.strip(),
                        goal=goal.strip(),
                        level=level,
                        duration=int(duration),
                        daily_time=int(daily_time)
                    )

                    st.session_state.learner_id = learner_id
                    st.session_state.current_plan = None
                    st.session_state.active_quiz = None
                    st.session_state.quiz_result = None

                    st.success(
                        "Learner profile created successfully!"
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to create learner profile: {error}"
                    )

    st.divider()

    st.subheader("Existing Learner Profiles")

    if learners:

        for learner in learners:

            st.write(
                f"**{learner['subject']}** — "
                f"{learner['level']} — "
                f"{learner['goal']}"
            )

    else:

        st.info("No learner profiles available yet.")


# ==========================================
# STUDY PLAN PAGE
# ==========================================

elif page == "Study Plan":

    st.header("📚 Personalized Study Plan")

    if not selected_learner:

        st.warning(
            "Please create a learner profile first."
        )

    else:

        st.write(
            f"**Subject:** {selected_learner['subject']}"
        )

        st.write(
            f"**Goal:** {selected_learner['goal']}"
        )

        st.write(
            f"**Level:** {selected_learner['level']}"
        )

        st.write(
            f"**Duration:** {selected_learner['duration']} days"
        )

        st.write(
            f"**Daily Study Time:** "
            f"{selected_learner['daily_time']} minutes"
        )

        if st.button(
            "🤖 Generate Personalized Study Plan",
            use_container_width=True
        ):

            with st.spinner(
                "Gemini AI is generating your study plan..."
            ):

                try:

                    plan = generate_study_plan(
                        subject=selected_learner["subject"],
                        goal=selected_learner["goal"],
                        level=selected_learner["level"],
                        duration=selected_learner["duration"],
                        daily_time=selected_learner["daily_time"]
                    )

                    validate_learning_plan(plan)

                    if len(plan["days"]) != selected_learner["duration"]:
                        raise ValueError(
                            "Generated plan does not match the requested duration. "
                            "Please regenerate the plan."
                        )

                    for day in plan["days"]:

                        if day["duration_minutes"] > selected_learner["daily_time"]:
                            raise ValueError(
                                f"Day {day['day']} exceeds your daily study time."
                            )

                    save_learning_plan(
                        selected_learner["id"],
                        plan
                    )

                    replace_topics(
                        selected_learner["id"],
                        plan["days"]
                    )

                    st.session_state.current_plan = plan

                    st.session_state.active_quiz = None
                    st.session_state.quiz_result = None

                    st.success(
                        "Your personalized study plan has been generated and saved!"
                    )

                except Exception as error:

                    st.error(
                        f"Unable to generate study plan: {error}"
                    )

        # Load plan from database if not already in session
        if st.session_state.current_plan is None:

            try:

                st.session_state.current_plan = load_saved_plan(
                    selected_learner["id"]
                )

            except Exception as error:

                st.error(
                    f"Unable to load saved plan: {error}"
                )

        plan = st.session_state.current_plan

        if plan:

            st.divider()

            st.subheader(plan["title"])

            st.write(plan["overview"])

            try:

                summary = get_plan_summary(plan)

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Days",
                    summary["total_days"]
                )

                col2.metric(
                    "Total Topics",
                    summary["total_topics"]
                )

                col3.metric(
                    "Study Hours",
                    summary["total_study_hours"]
                )

            except Exception as error:

                st.warning(
                    f"Unable to calculate plan summary: {error}"
                )

            st.divider()

            st.subheader("Day-wise Learning Schedule")

            for day in plan["days"]:

                with st.expander(
                    f"Day {day['day']}: {day['topic']}",
                    expanded=False
                ):

                    st.write("**Topic:**", day["topic"])

                    st.write(
                        "**Learning Objective:**",
                        day["objective"]
                    )

                    st.write(
                        "**Duration:**",
                        f"{day['duration_minutes']} minutes"
                    )

                    st.write("**Activities:**")

                    for activity in day["activities"]:

                        st.write(f"- {activity}")

            st.divider()

            st.subheader("Update Topic Progress")

            try:

                topics = get_topics(
                    selected_learner["id"]
                )

                if topics:

                    for topic in topics:

                        col1, col2, col3 = st.columns(
                            [3, 2, 1]
                        )

                        with col1:

                            st.write(
                                topic["topic_name"]
                            )

                        with col2:

                            current_status = topic["status"]

                            status_options = [
                                "Pending",
                                "Completed"
                            ]

                            if current_status not in status_options:
                                current_status = "Pending"

                            new_status = st.selectbox(
                                "Status",
                                status_options,
                                index=status_options.index(
                                    current_status
                                ),
                                key=f"status_{topic['id']}"
                            )

                        with col3:

                            if st.button(
                                "Update",
                                key=f"update_{topic['id']}"
                            ):

                                try:

                                    update_topic_status(
                                        topic["id"],
                                        new_status
                                    )

                                    st.success(
                                        "Topic status updated."
                                    )

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Update failed: {error}"
                                    )

                else:

                    st.info("No topics found.")

            except Exception as error:

                st.error(
                    f"Unable to load topics: {error}"
                )

        else:

            st.info(
                "No study plan found. Click the generate button to create one."
            )


# ==========================================
# PRACTICE QUIZ PAGE
# ==========================================

elif page == "Practice Quiz":

    st.header("📝 Practice Quiz")

    if not selected_learner:

        st.warning(
            "Please create a learner profile first."
        )

    else:

        try:

            topics = get_topics(
                selected_learner["id"]
            )

        except Exception as error:

            st.error(
                f"Unable to load topics: {error}"
            )

            topics = []

        if not topics:

            st.info(
                "Please generate a study plan before taking a quiz."
            )

        else:

            topic_names = [
                topic["topic_name"]
                for topic in topics
            ]

            selected_topic = st.selectbox(
                "Select a topic for practice",
                topic_names
            )

            # Reset quiz when selected topic changes
            if (
                st.session_state.active_quiz_topic
                != selected_topic
            ):

                st.session_state.active_quiz = None
                st.session_state.quiz_result = None

                st.session_state.active_quiz_topic = selected_topic

            if st.button(
                "🤖 Generate 5 MCQ Questions",
                use_container_width=True
            ):

                with st.spinner(
                    "Gemini AI is generating your quiz..."
                ):

                    try:

                        quiz = generate_topic_quiz(
                            subject=selected_learner["subject"],
                            topic=selected_topic,
                            level=selected_learner["level"]
                        )

                        validate_quiz(quiz)

                        st.session_state.active_quiz = quiz

                        st.session_state.quiz_result = None

                        st.success(
                            "Quiz generated successfully!"
                        )

                    except Exception as error:

                        st.error(
                            f"Unable to generate quiz: {error}"
                        )

            quiz = st.session_state.active_quiz

            if quiz:

                st.divider()

                st.subheader(
                    f"Quiz: {selected_topic}"
                )

                st.write(
                    "Answer all 5 questions and submit your answers."
                )

                with st.form("quiz_form"):

                    student_answers = []

                    for index, question in enumerate(
                        quiz["questions"],
                        start=1
                    ):

                        st.markdown(
                            f"**Q{index}. {question['question']}**"
                        )

                        options = [
                            "Select an answer",
                            "A",
                            "B",
                            "C",
                            "D"
                        ]

                        selected_answer = st.selectbox(
                            f"Choose your answer for Question {index}",
                            options,
                            format_func=lambda option, q=question: (
                                "Select an answer"
                                if option == "Select an answer"
                                else f"{option}. {q['options'][option]}"
                            ),
                            key=f"answer_{selected_topic}_{index}"
                        )

                        if selected_answer == "Select an answer":
                            student_answers.append(None)
                        else:
                            student_answers.append(selected_answer)

                        st.divider()

                    submitted = st.form_submit_button(
                        "Submit Quiz",
                        use_container_width=True
                    )

                    if submitted:

                        if None in student_answers:

                            st.error(
                                "Please answer all 5 questions before submitting."
                            )

                        else:

                            try:

                                result = evaluate_quiz(
                                    quiz["questions"],
                                    student_answers
                                )

                                save_quiz_attempt(
                                    learner_id=selected_learner["id"],
                                    topic_name=selected_topic,
                                    score=result["score"],
                                    total_questions=result["total_questions"],
                                    correct_count=result["correct_count"]
                                )

                                st.session_state.quiz_result = result

                                st.success(
                                    "Your quiz has been evaluated and saved!"
                                )

                            except Exception as error:

                                st.error(
                                    f"Unable to evaluate quiz: {error}"
                                )

                # Display result outside the form
                result = st.session_state.quiz_result

                if result:

                    st.divider()

                    st.subheader("📊 Quiz Result")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Score",
                        f"{result['score']}%"
                    )

                    col2.metric(
                        "Correct Answers",
                        result["correct_count"]
                    )

                    col3.metric(
                        "Wrong Answers",
                        result["wrong_count"]
                    )

                    if result["score"] >= 80:

                        st.success(
                            "Excellent work! You have a strong understanding of this topic."
                        )

                    elif result["score"] >= 60:

                        st.info(
                            "Good effort! Practice a little more to improve."
                        )

                    else:

                        st.warning(
                            "You need more practice on this topic. Review the explanations below."
                        )

                    st.subheader("Answer Explanations")

                    for item in result["results"]:

                        with st.expander(
                            f"Question {item['question_number']}"
                        ):

                            st.write(item["question"])

                            st.write(
                                "Your Answer:",
                                item["student_answer"]
                            )

                            st.write(
                                "Correct Answer:",
                                item["correct_answer"]
                            )

                            if item["is_correct"]:

                                st.success("Correct answer!")

                            else:

                                st.error("Incorrect answer.")

                            st.write(
                                "**Explanation:**",
                                item["explanation"]
                            )

                    # Recommendation after quiz
                    try:

                        history = get_quiz_history(
                            selected_learner["id"]
                        )

                        normalized_history = normalize_quiz_history(
                            history
                        )

                        weak_topics = identify_weak_topics(
                            normalized_history
                        )

                        recommendation = get_next_recommendation(
                            topics,
                            normalized_history,
                            weak_topics
                        )

                        st.subheader("💡 Learning Recommendation")

                        st.info(
                            recommendation["message"]
                        )

                    except Exception as error:

                        st.warning(
                            f"Unable to generate recommendation: {error}"
                        )


# ==========================================
# PROGRESS DASHBOARD PAGE
# ==========================================

elif page == "Progress Dashboard":

    st.header("📊 Learning Progress Dashboard")

    if not selected_learner:

        st.warning(
            "Please create a learner profile first."
        )

    else:

        try:

            summary = get_dashboard_summary(
                selected_learner["id"]
            )

            topics = summary.get("topics", [])

            total_topics = summary.get(
                "total_topics",
                len(topics)
            )

            completed_topics = summary.get(
                "completed_topics",
                0
            )

            quiz_history = get_quiz_history(
                selected_learner["id"]
            )

            normalized_history = normalize_quiz_history(
                quiz_history
            )

            # Calculate completion percentage
            progress = (
                completed_topics / total_topics
                if total_topics > 0
                else 0
            )

            # Dashboard metrics
            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Topics",
                total_topics
            )

            col2.metric(
                "Completed Topics",
                completed_topics
            )

            col3.metric(
                "Pending Topics",
                max(total_topics - completed_topics, 0)
            )

            col4.metric(
                "Quiz Attempts",
                len(quiz_history)
            )

            st.divider()

            st.subheader("Overall Learning Progress")

            st.progress(
                min(max(progress, 0.0), 1.0)
            )

            st.write(
                f"**{round(progress * 100, 2)}% Completed**"
            )

            st.divider()

            # Topic status
            st.subheader("📚 Topic Completion Status")

            if topics:

                for topic in topics:

                    topic_name = topic["topic_name"]

                    status = topic["status"]

                    if status.lower() == "completed":

                        st.success(
                            f"✅ {topic_name} — Completed"
                        )

                    else:

                        st.warning(
                            f"⏳ {topic_name} — Pending"
                        )

            else:

                st.info(
                    "No topics available. Generate a study plan first."
                )

            st.divider()

            # Quiz history
            st.subheader("📝 Recent Quiz Performance")

            if quiz_history:

                for attempt in quiz_history:

                    score = float(
                        attempt.get(
                            "score",
                            attempt.get("score_percent", 0)
                        )
                    )

                    st.write(
                        f"**Topic:** {attempt['topic_name']}"
                    )

                    st.write(
                        f"**Score:** {score}%"
                    )

                    st.write(
                        f"**Correct Answers:** "
                        f"{attempt['correct_count']}/"
                        f"{attempt['total_questions']}"
                    )

                    st.caption(
                        f"Attempted at: {attempt['attempted_at']}"
                    )

                    st.divider()

            else:

                st.info(
                    "No quiz attempts yet. Start practicing to see your performance."
                )

            # Weak topic identification
            st.subheader("🎯 Weak Topics")

            weak_topics = identify_weak_topics(
                normalized_history
            )

            if weak_topics:

                for weak_topic in weak_topics:

                    st.error(
                        f"{weak_topic['topic']} — "
                        f"Average Score: "
                        f"{weak_topic['average_score']}%"
                    )

            else:

                st.success(
                    "No weak topics identified yet. Keep learning!"
                )

            st.divider()

            # Next recommendation
            st.subheader("💡 Recommended Next Step")

            recommendation = get_next_recommendation(
                topics,
                normalized_history,
                weak_topics
            )

            st.info(
                recommendation["message"]
            )

        except Exception as error:

            st.error(
                f"Unable to load dashboard: {error}"
            )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Personalized Learning Coach | "
    "Powered by Python, Streamlit, SQLite and Google Gemini AI"
)
