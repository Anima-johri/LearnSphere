import csv
from app import create_app
from app.extensions import db
from app.models import QuizQuestion

app = create_app()

def seed_quiz():
    with app.app_context():

        print("🧹 Clearing old data...")
        db.session.query(QuizQuestion).delete()

        print("📥 Reading CSV...")

        with open('mcq_questions.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                question = QuizQuestion(
                    id=int(row["id"]),
                    course_id=int(row["course_id"]),
                    question_text=row["question_text"],
                    option_a=row["option_a"],
                    option_b=row["option_b"],
                    option_c=row["option_c"],
                    option_d=row["option_d"],
                    correct_answer=row["correct_answer"]
                )

                db.session.add(question)

        db.session.commit()
        print("✅ DONE! Data inserted successfully!")

if __name__ == "__main__":
    seed_quiz()