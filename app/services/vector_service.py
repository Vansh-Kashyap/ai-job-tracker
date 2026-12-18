from app.vector_database import collection
from app.services.embedding_service import generate_embedding
from app.models.application import Application


def build_application_document(application: Application) -> str:
    fields = [
        application.company,
        application.job_title,
        application.location,
    ]
    result = ", ".join(filter(None, fields))
    
    return result


import logging

logger = logging.getLogger(__name__)


def store_application_embedding(
    application_id: int,
    user_id: int,
    text: str
):
    try:
        embedding = generate_embedding(text)

        collection.upsert(
            ids=[str(application_id)],
            embeddings=[embedding],
            documents=[text],
            metadatas=[
                {
                    "application_id": application_id,
                    "user_id": user_id
                }
            ]
        )

    except Exception:
        logger.exception(
            "Vector storage failed for application %s",
            application_id
        )
        raise
 
def delete_application_embedding(application_id: int):
  try:
      collection.delete(ids=[str(application_id)])
  except Exception:
      logger.exception("Vector Deletion Failed for Application %s",
             application_id
      )
      raise
       
# if __name__ == "__main__":
#     result = collection.get(ids=["9"], include=["embeddings"])
# print(len(result["embeddings"][0])) 


# if __name__ == "__main__":

#  def search_application_embeddings(
#     user_id: int,
#     query: str,
#     top_k: int = 3,
# ):
#   search = generate_embedding(query)
#   result = collection.query(
#     query_embeddings=[search],
#     n_results=top_k,
#     where={"user_id": user_id},
#     include=["distances", "documents", "metadatas"]
# )
#   print(result)

# search_application_embeddings(10,"Frontend Developer", 2)
  





    # for item in applications:
    #     store_application_embedding(
    #         item["id"],
    #         item["userId"],
    #         item["text"]
    #     )

    # print("Total Count:", collection.count())

    # print(collection.get(
    #     include=["documents", "metadatas"]
    # ))