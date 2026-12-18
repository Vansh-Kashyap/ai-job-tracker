from sentence_transformers import SentenceTransformer
from sentence_transformers import util


applications = [
    "Senior Consultant at Deloitte. React, microfrontends and system design.",

    "Software Engineer at Microsoft. Python, FastAPI and REST APIs.",

    "UI Engineer at Amazon. Component architecture and web performance.",

    "Application Developer at Accenture. Angular and TypeScript."
]
model = SentenceTransformer("all-MiniLM-L6-v2")

def calculate_similarity(
    vector1: list[float],
    vector2: list[float]
) -> float:
  return util.cos_sim(vector1, vector2).item()

def generate_embedding(text: str) -> list[float]:
 embedding = model.encode(text)
 return embedding.tolist()
# search = generate_embedding("Angular and TypeScript developer")

# for item in applications:
#   result = generate_embedding(item)
# #   print("Dimensions:", len(result))
# #   print("Type:", type(result))
# #   print("First 10 values:", result[:10])
#   print("Similarity", calculate_similarity(result, search))


def semantic_search(
    query: str,
    applications: list[dict],
    top_k: int = 3
):
    search = generate_embedding(query)
    results = []

    for item in applications:
        application = generate_embedding(item["text"])
        result = calculate_similarity(search, application)

        results.append({
            "application_id": item["id"],
            "similarity": result
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:top_k]
  

   



   