import csv
import json
from app import create_app
from app.extensions import db
from app.models import CourseModule

app = create_app()

def seed_modules():
    with app.app_context():

        print("🧹 Clearing old modules...")
        db.session.query(CourseModule).delete()

        with open('advanced_modules.csv', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for idx, row in enumerate(reader, start=1):

                module = CourseModule(
                    id=int(row["id"]),
                    course_id=int(row["course_id"]),
                    title=row["title"],
                    content=row["content"],
                    
                    # ✅ REQUIRED FIELDS FIXED
                    order=idx,
                    video_url="",  # or None
                    resources=json.dumps([])  # empty JSON array
                )

                db.session.add(module)

        db.session.commit()
        print("✅ Modules inserted successfully!")

if __name__ == "__main__":
    seed_modules()