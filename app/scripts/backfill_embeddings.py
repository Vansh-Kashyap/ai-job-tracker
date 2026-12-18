import time

from app.database import SessionLocal
from app.models.application import Application
from app.models.user import User

from app.services.vector_service import (
    build_application_document,
    store_application_embedding
)


def backfill_embeddings():
    db = SessionLocal()

    success_count = 0
    failed_count = 0
    failed_ids = []
    max_attempts = 3

    try:
        applications = db.query(Application).all()

        print("Starting embedding backfill...")

        for application in applications:

            for attempt in range(max_attempts):
                try:
                    document = build_application_document(application)

                    store_application_embedding(
                        application.id,
                        application.user_id,
                        document
                    )

                    success_count += 1

                    print(
                        f"Application {application.id} indexed successfully"
                    )

                    break

                except Exception as e:
                    print(
                        f"Application {application.id} - "
                        f"Attempt {attempt + 1} failed: {e}"
                    )

                    if attempt < max_attempts - 1:
                        time.sleep(2 ** attempt)

                    else:
                        failed_count += 1
                        failed_ids.append(application.id)

        print("\nBackfill completed.")
        print(f"Total applications: {len(applications)}")
        print(f"Successfully indexed: {success_count}")
        print(f"Failed: {failed_count}")
        print(f"Failed application IDs: {failed_ids}")

    finally:
        db.close()


if __name__ == "__main__":
    backfill_embeddings()