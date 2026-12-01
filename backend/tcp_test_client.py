"""Optional terminal smoke test for the TCP server."""
from backend.tcp_client import AdmissionTCPClient

if __name__ == "__main__":
    client = AdmissionTCPClient()
    try:
        print("Connected. Type exit to quit.")
        while True:
            question = input("You: ").strip()
            if not question:
                continue
            if question.lower() == "exit":
                break
            result = client.send(question)
            print("\nAssistant:", result.get("response", ""))
            for source in result.get("sources", []):
                print(f"Source: {source.get('source')} — page {source.get('page')}")
            print()
    finally:
        client.close()
