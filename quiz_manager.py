
# ---------------------------------
# QUIZ VALIDATION
# ---------------------------------

def validate_quiz(quiz):
    """
    Validate AI-generated quiz.
    Expected: 5 MCQ questions.
    """

    if not isinstance(quiz, dict):
        raise ValueError("Quiz must be a JSON object.")

    questions = quiz.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Questions must be a list.")

    if len(questions) != 5:
        raise ValueError("Quiz must contain exactly 5 questions.")

    valid_answers = ["A", "B", "C", "D"]

    for index, question in enumerate(questions, start=1):

        if not isinstance(question, dict):
            raise ValueError(
                f"Question {index} must be an object."
            )

        # Validate question text
        question_text = question.get("question")

        if (
            not isinstance(question_text, str)
            or not question_text.strip()
        ):
            raise ValueError(
                f"Question {index} text is missing."
            )

        # Validate options
        options = question.get("options")

        if not isinstance(options, dict):
            raise ValueError(
                f"Options missing in Question {index}."
            )

        if set(options.keys()) != set(valid_answers):
            raise ValueError(
                f"Question {index} must have A, B, C and D options."
            )

        for option in valid_answers:

            if (
                not isinstance(options[option], str)
                or not options[option].strip()
            ):
                raise ValueError(
                    f"Option {option} is invalid in Question {index}."
                )

        # Validate correct answer
        correct_answer = question.get("correct_answer")

        if correct_answer not in valid_answers:
            raise ValueError(
                f"Invalid correct answer in Question {index}."
            )

        # Validate explanation
        explanation = question.get("explanation")

        if (
            not isinstance(explanation, str)
            or not explanation.strip()
        ):
            raise ValueError(
                f"Explanation missing in Question {index}."
            )

    return True


# ---------------------------------
# EVALUATE STUDENT ANSWERS
# ---------------------------------

def evaluate_quiz(questions, student_answers):
    """
    Compare student answers with correct answers.
    Calculate score and return detailed results.
    """

    if not isinstance(questions, list):
        raise ValueError("Questions must be a list.")

    if len(questions) != 5:
        raise ValueError("Quiz must contain exactly 5 questions.")

    if not isinstance(student_answers, list):
        raise ValueError("Student answers must be a list.")

    if len(student_answers) != len(questions):
        raise ValueError("Answer count does not match question count.")

    correct_count = 0
    results = []

    for index, question in enumerate(questions):

        correct_answer = question["correct_answer"]

        student_answer = student_answers[index]

        is_correct = student_answer == correct_answer

        if is_correct:
            correct_count += 1

        results.append({
            "question_number": index + 1,
            "question": question["question"],
            "student_answer": student_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question["explanation"]
        })

    total_questions = len(questions)

    score = round(
        (correct_count / total_questions) * 100,
        2
    )

    return {
        "score": score,
        "total_questions": total_questions,
        "correct_count": correct_count,
        "wrong_count": total_questions - correct_count,
        "results": results
    }


# ---------------------------------
# IDENTIFY WEAK TOPICS
# ---------------------------------

def identify_weak_topics(quiz_history, threshold=60):
    """
    Identify topics where the student's average score
    is below the given threshold.
    """

    if not isinstance(quiz_history, list):
        raise ValueError("Quiz history must be a list.")

    topic_scores = {}

    for attempt in quiz_history:

        topic = attempt["topic_name"]
        score = attempt["score"]

        if topic not in topic_scores:
            topic_scores[topic] = []

        topic_scores[topic].append(float(score))

    weak_topics = []

    for topic, scores in topic_scores.items():

        average_score = sum(scores) / len(scores)

        if average_score < threshold:

            weak_topics.append({
                "topic": topic,
                "average_score": round(average_score, 2),
                "attempts": len(scores)
            })

    return weak_topics


# ---------------------------------
# NEXT TOPIC RECOMMENDATION
# ---------------------------------

def get_next_recommendation(
    topics,
    quiz_history,
    weak_topics=None
):
    """
    Recommend revision or the next pending topic.
    """

    if not isinstance(topics, list):
        raise ValueError("Topics must be a list.")

    if weak_topics is None:
        weak_topics = identify_weak_topics(quiz_history)

    # Check weak topics first
    if weak_topics:

        weakest_topic = min(
            weak_topics,
            key=lambda item: item["average_score"]
        )

        return {
            "type": "revision",
            "topic": weakest_topic["topic"],
            "message": (
                f"Revise {weakest_topic['topic']} because "
                f"your average score is "
                f"{weakest_topic['average_score']}%."
            )
        }

    # Get completed topics
    completed_topics = set()

    for attempt in quiz_history:
        if attempt.get("score", 0) >= 60:
            completed_topics.add(attempt["topic_name"])

    # Recommend a topic not yet completed
    for topic in topics:

        if isinstance(topic, dict):
            topic_name = topic.get("topic_name")
            status = topic.get("status", "Pending")

            if status.lower() != "completed":
                return {
                    "type": "next_topic",
                    "topic": topic_name,
                    "message": f"Start learning {topic_name}."
                }

        else:
            if topic not in completed_topics:
                return {
                    "type": "next_topic",
                    "topic": topic,
                    "message": f"Start learning {topic}."
                }

    return {
        "type": "completed",
        "topic": None,
        "message": "Great job! You have completed all topics."
    }


# ---------------------------------
# TEST THE FILE
# ---------------------------------

if __name__ == "__main__":

    sample_questions = [
        {
            "question": "What is Python?",
            "options": {
                "A": "Programming Language",
                "B": "Operating System",
                "C": "Database",
                "D": "Browser"
            },
            "correct_answer": "A",
            "explanation": "Python is a programming language."
        },
        {
            "question": "Which keyword defines a function?",
            "options": {
                "A": "class",
                "B": "def",
                "C": "for",
                "D": "if"
            },
            "correct_answer": "B",
            "explanation": "The def keyword defines a function."
        },
        {
            "question": "Which data type stores text?",
            "options": {
                "A": "int",
                "B": "float",
                "C": "str",
                "D": "bool"
            },
            "correct_answer": "C",
            "explanation": "The str data type stores text."
        },
        {
            "question": "Which symbol is used for comments?",
            "options": {
                "A": "//",
                "B": "#",
                "C": "/*",
                "D": "<!--"
            },
            "correct_answer": "B",
            "explanation": "Python uses # for single-line comments."
        },
        {
            "question": "Which function displays output?",
            "options": {
                "A": "input()",
                "B": "read()",
                "C": "print()",
                "D": "show()"
            },
            "correct_answer": "C",
            "explanation": "print() displays output."
        }
    ]

    student_answers = ["A", "B", "C", "B", "D"]

    try:

        validate_quiz({
            "questions": sample_questions
        })

        print("Quiz validation successful!")

        result = evaluate_quiz(
            sample_questions,
            student_answers
        )

        print("\nQuiz Result")
        print("Score:", result["score"], "%")
        print("Correct:", result["correct_count"])
        print("Wrong:", result["wrong_count"])

        for item in result["results"]:

            print(
                f"\nQuestion {item['question_number']}: "
                f"{'Correct' if item['is_correct'] else 'Wrong'}"
            )

            print("Explanation:", item["explanation"])

        history = [
            {
                "topic_name": "Python Basics",
                "score": 40
            },
            {
                "topic_name": "Python Basics",
                "score": 50
            }
        ]

        weak_topics = identify_weak_topics(history)

        print("\nWeak Topics:", weak_topics)

        recommendation = get_next_recommendation(
            ["Python Basics", "Python Data Types"],
            history,
            weak_topics
        )

        print("\nRecommendation:", recommendation)

    except (ValueError, KeyError, TypeError) as error:

        print("Quiz Error:", error)
