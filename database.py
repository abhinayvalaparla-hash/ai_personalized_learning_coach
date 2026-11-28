
import sqlite3
import json

DB_NAME = "learning_coach.db"


# Database connection
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def init_db():

    conn = get_connection()
    cursor = conn.cursor()

    # Student details table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            goal TEXT NOT NULL,
            level TEXT NOT NULL,
            duration INTEGER NOT NULL,
            daily_time INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Learning plan table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            plan_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id)
        )
    """)

    # Topics table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            topic_name TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (learner_id) REFERENCES learners(id)
        )
    """)

    # Quiz attempts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            topic_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_count INTEGER NOT NULL,
            attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id)
        )
    """)

    conn.commit()
    conn.close()


# Save student details
def create_learner(subject, goal, level, duration, daily_time):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO learners
        (subject, goal, level, duration, daily_time)
        VALUES (?, ?, ?, ?, ?)
    """, (subject, goal, level, duration, daily_time))

    learner_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return learner_id


# Get all students
def get_all_learners():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM learners ORDER BY id DESC")

    learners = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return learners


# Save learning plan
def save_learning_plan(learner_id, plan):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO learning_plans
        (learner_id, plan_data)
        VALUES (?, ?)
    """, (learner_id, json.dumps(plan)))

    conn.commit()
    conn.close()


# Get latest learning plan
def get_latest_plan(learner_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT plan_data FROM learning_plans
        WHERE learner_id = ?
        ORDER BY id DESC LIMIT 1
    """, (learner_id,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return json.loads(result["plan_data"])

    return None


# Save topics
def replace_topics(learner_id, days):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM topics WHERE learner_id = ?",
        (learner_id,)
    )

    for day in days:

        cursor.execute("""
            INSERT INTO topics
            (learner_id, topic_name, status)
            VALUES (?, ?, 'Pending')
        """, (learner_id, day["topic"]))

    conn.commit()
    conn.close()


# Get topics
def get_topics(learner_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM topics
        WHERE learner_id = ?
        ORDER BY id
    """, (learner_id,))

    topics = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return topics


# Update topic status
def update_topic_status(topic_id, status):

    allowed_status = ["Pending", "In Progress", "Completed"]

    if status not in allowed_status:
        raise ValueError("Invalid topic status")

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE topics
        SET status = ?
        WHERE id = ?
    """, (status, topic_id))

    conn.commit()
    conn.close()


# Save quiz result
def save_quiz_attempt(
    learner_id,
    topic_name,
    score,
    total_questions,
    correct_count
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_attempts
        (learner_id, topic_name, score,
         total_questions, correct_count)
        VALUES (?, ?, ?, ?, ?)
    """, (
        learner_id,
        topic_name,
        score,
        total_questions,
        correct_count
    ))

    conn.commit()
    conn.close()


# Get quiz history
def get_quiz_history(learner_id, limit=10):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            topic_name,
            score AS score_percent,
            correct_count,
            total_questions,
            attempted_at
        FROM quiz_attempts
        WHERE learner_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (learner_id, limit))

    history = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return history


# Dashboard summary
def get_dashboard_summary(learner_id):

    topics = get_topics(learner_id)

    history = get_quiz_history(learner_id, 1000)

    completed = sum(
        1 for topic in topics
        if topic["status"] == "Completed"
    )

    next_topic = next(
        (
            topic["topic_name"]
            for topic in topics
            if topic["status"] != "Completed"
        ),
        None
    )

    return {
        "total_topics": len(topics),
        "completed_topics": completed,
        "quiz_attempts": len(history),
        "topics": topics,
        "next_topic": next_topic
    }


# Run database directly for testing
if __name__ == "__main__":

    init_db()

    print("Database created successfully!")
    print("All tables are ready!")
