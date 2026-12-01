
from backend.chroma_store import retrieve_context

queries = [
    "What is the eligibility criteria for B.Tech?",
    "What subjects are compulsory for B.Tech admission?",
    "What is the minimum percentage required for B.Tech?",
    "Is there any relaxation in eligibility marks for SC/ST candidates?",
    "Does the university offer B.Tech lateral entry?",
    "What is the eligibility criteria for M.Tech?",
    "What are the admission requirements for MCA?",
    "What scholarships are available for students?",
    "What is the tuition fee for B.Tech?",
    "Does Silicon University provide hostel facilities?",
    "What placement opportunities are available?",
    "Which companies recruit students?",
    "What laboratory facilities are available?",
    "Can I get admission if I studied Biology instead of Computer Science?",
    "What are the admission requirements for undergraduate programmes?"
]

for query in queries:

    print("\n" + "=" * 85)
    print("QUERY:", query)
    print("=" * 85)

    results = retrieve_context(query, top_k=4)

    if not results:
        print("NO RESULTS FOUND")
        continue

    for rank, result in enumerate(results, start=1):

        print(
            f"\nRank {rank} | "
            f"Section: {result['section']} | "
            f"Page: {result['page']} | "
            f"Distance: {result['distance']:.4f}"
        )

        print("Content:", result["content"][:350].replace("\n", " "))

print("\n\nBATCH TEST COMPLETED.")
