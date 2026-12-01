
from backend.chroma_store import retrieve_context

query = "What is the eligibility criteria for B.Tech?"

print("\nQUERY:", query)

results = retrieve_context(query)

print("\nTOTAL RESULTS:", len(results))

if not results:
    print("\nNo relevant results found.")

for i, result in enumerate(results, start=1):

    print("\n" + "=" * 60)
    print("RESULT", i)
    print("=" * 60)

    print("Section:", result["section"])
    print("Page:", result["page"])
    print("Distance:", result["distance"])

    print("\nContent:")
    print(result["content"])

print("\nTEST COMPLETED.")
