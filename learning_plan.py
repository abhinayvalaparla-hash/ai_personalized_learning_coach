
# ---------------------------------
# LEARNING PLAN VALIDATION
# ---------------------------------

def validate_learning_plan(plan):
    """
    Validate the AI-generated learning plan.

    Expected structure:
    {
        "title": "...",
        "overview": "...",
        "days": [...]
    }
    """

    # Check whether plan is a dictionary
    if not isinstance(plan, dict):
        raise ValueError("Learning plan must be a JSON object.")

    # Check title
    if not isinstance(plan.get("title"), str) or not plan["title"].strip():
        raise ValueError("Learning plan title is missing.")

    # Check overview
    if not isinstance(plan.get("overview"), str):
        raise ValueError("Learning plan overview is missing.")

    # Check days
    days = plan.get("days")

    if not isinstance(days, list) or len(days) == 0:
        raise ValueError("Learning plan must contain at least one day.")

    # Validate each day
    for index, day in enumerate(days, start=1):

        if not isinstance(day, dict):
            raise ValueError(f"Day {index} must be an object.")

        # Validate day number
        day_number = day.get("day")

        if day_number != index:
            raise ValueError(
                f"Invalid day number at position {index}."
            )

        # Validate topic
        topic = day.get("topic")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError(
                f"Topic is missing for Day {index}."
            )

        # Validate objective
        objective = day.get("objective")

        if not isinstance(objective, str) or not objective.strip():
            raise ValueError(
                f"Objective is missing for Day {index}."
            )

        # Validate duration
        duration = day.get("duration_minutes")

        if (
            not isinstance(duration, int)
            or isinstance(duration, bool)
            or duration <= 0
        ):
            raise ValueError(
                f"Invalid duration for Day {index}."
            )

        # Validate activities
        activities = day.get("activities")

        if not isinstance(activities, list) or len(activities) == 0:
            raise ValueError(
                f"Activities are missing for Day {index}."
            )

        for activity in activities:

            if not isinstance(activity, str) or not activity.strip():
                raise ValueError(
                    f"Invalid activity found on Day {index}."
                )

    return True


# ---------------------------------
# GET TOPICS FROM LEARNING PLAN
# ---------------------------------

def extract_topics(plan):
    """
    Extract topic names from the learning plan.
    """

    validate_learning_plan(plan)

    topics = []

    for day in plan["days"]:

        topic_name = day["topic"].strip()

        topics.append(topic_name)

    return topics


# ---------------------------------
# GET TOTAL STUDY DURATION
# ---------------------------------

def get_total_study_time(plan):
    """
    Calculate total study time in minutes.
    """

    validate_learning_plan(plan)

    total_time = 0

    for day in plan["days"]:

        total_time += day["duration_minutes"]

    return total_time


# ---------------------------------
# GET PLAN SUMMARY
# ---------------------------------

def get_plan_summary(plan):
    """
    Return a simple summary of the learning plan.
    """

    validate_learning_plan(plan)

    total_days = len(plan["days"])

    total_minutes = get_total_study_time(plan)

    topics = extract_topics(plan)

    summary = {
        "title": plan["title"],
        "overview": plan["overview"],
        "total_days": total_days,
        "total_topics": len(topics),
        "total_study_minutes": total_minutes,
        "total_study_hours": round(total_minutes / 60, 2),
        "topics": topics
    }

    return summary


# ---------------------------------
# TEST THE FILE
# ---------------------------------

if __name__ == "__main__":

    sample_plan = {
        "title": "Python Learning Plan",
        "overview": "A beginner-friendly Python study plan.",
        "days": [
            {
                "day": 1,
                "topic": "Python Introduction",
                "objective": "Understand Python basics.",
                "duration_minutes": 45,
                "activities": [
                    "Learn Python introduction",
                    "Understand variables",
                    "Practice simple programs"
                ]
            },
            {
                "day": 2,
                "topic": "Python Data Types",
                "objective": "Understand Python data types.",
                "duration_minutes": 45,
                "activities": [
                    "Learn integers and strings",
                    "Practice lists",
                    "Solve exercises"
                ]
            }
        ]
    }

    try:

        validate_learning_plan(sample_plan)

        print("Learning plan validation successful!")

        print("\nPlan Summary:")

        print(get_plan_summary(sample_plan))

    except ValueError as error:

        print("Validation Error:", error)
