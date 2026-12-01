
from backend.groq_engine import generate_ai_response


queries = [
    "What is the eligibility criteria for B.Tech?",
    "What is the minimum percentage required for B.Tech?",
    "What is the eligibility criteria for M.Tech?",
    "What is the tuition fee for B.Tech?",
    "What scholarships are available for students?",
    "Does Silicon University provide hostel facilities?",
    "Can I get admission if I studied Biology instead of Computer Science?",
]


for query in queries:

    print("\n" + "=" * 80)
    print("STUDENT QUESTION:", query)
    print("=" * 80)

    result = generate_ai_response(query)

    print("\nAI RESPONSE:")
    print(result["response"])

    print("\nSOURCES:")

    if result["sources"]:
        for source in result["sources"]:
            print(
                f"- {source['source']} | Page {source['page']}"
            )
    else:
        print("No sources retrieved.")

print("\nRAG TEST COMPLETED.")
