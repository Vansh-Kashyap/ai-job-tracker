from app.database import SessionLocal
from app.models.application import Application
from app.models.user import User
from app.vector_database import collection

from app.services.vector_service import (
    build_application_document,
    store_application_embedding,
    delete_application_embedding
)


def reconcile_embeddings():
    db = SessionLocal()
    missing_count = 0
    updated_count = 0
    skipped_count = 0
    deleted_count = 0
    failed_count = 0

    try:
        # 1. Fetch all applications from SQLite
        applications = db.query(Application).all()
        
        # 2. Fetch all records from ChromaDB
        vector_records = collection.get(
            include=["documents", "metadatas"]
        )

        # 3. Convert ChromaDB records into a dictionary
        formatted_data = {
            doc_id: {
                "document": doc,
                "metadata": meta
            }
            for doc_id, doc, meta in zip(
                vector_records["ids"],
                vector_records["documents"],
                vector_records["metadatas"]
            )
        }

        print("Starting vector reconciliation...")

        # 4. Handle missing and outdated vectors
        for application in applications:

            application_id = str(application.id)

            try:
                document = build_application_document(application)

                existing_vector = formatted_data.get(application_id)

                expected_metadata = {
                    "application_id": application.id,
                    "user_id": application.user_id
                }

                # Scenario 1: Missing vector
                if existing_vector is None:

                    store_application_embedding(
                        application.id,
                        application.user_id,
                        document
                    )

                    missing_count += 1

                    print(f"Application {application_id}: Missing vector generated")

                # Scenario 2: Outdated document or incorrect metadata
                elif (
    existing_vector["document"] != document
    or any(
        (existing_vector["metadata"] or {}).get(key) != value
        for key, value in expected_metadata.items()
    )
):

                    store_application_embedding(
                        application.id,
                        application.user_id,
                        document
                    )

                    updated_count += 1


                # Scenario 3: Everything is synchronized
                else:
                    skipped_count += 1

                    print(f"Application {application_id}: Already synchronized")

            except Exception as e:
                failed_count += 1

                print(f"Application {application_id}: Indexing failed - {e}")

        # 5. Identify orphaned vectors
        sqlite_ids = {
            str(application.id)
            for application in applications
        }

        vector_ids = set(formatted_data.keys())

        orphaned_ids = vector_ids - sqlite_ids

        # 6. Delete orphaned vectors
        for application_id in orphaned_ids:
            try:
                delete_application_embedding(int(application_id))

                deleted_count += 1

                print(f"Application {application_id}: Orphaned vector deleted")

            except Exception as e:
                failed_count += 1

                print(f"Application {application_id}: Vector deletion failed - {e}")

        # 7. Print final summary
        print("\nReconciliation completed.")
        print(f"Total SQLite applications: {len(applications)}")
        print(f"Missing vectors generated: {missing_count}")
        print(f"Outdated vectors updated: {updated_count}")
        print(f"Unchanged vectors skipped: {skipped_count}")
        print(f"Orphaned vectors deleted: {deleted_count}")
        print(f"Failed operations: {failed_count}")
        

    finally:
        db.close()


if __name__ == "__main__":
    reconcile_embeddings()