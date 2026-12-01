import socket
import json

HOST = "127.0.0.1"
PORT = 5000

def receive_message(client, buffer):
    while b"\n" not in buffer:
        data = client.recv(4096)
        if not data:
            return None, buffer
        buffer += data
    raw_message, _, buffer = buffer.partition(b"\n")
    message = json.loads(raw_message.decode("utf-8"))
    return message, buffer

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    buffer = b""
    try:
        client.connect((HOST, PORT))
        print("[CONNECTED] Successfully connected to server.")
        print("Type 'exit' to disconnect.\n")
        while True:
            message = input("You: ").strip()
            if not message:
                continue
            client.sendall(
                (message + "\n").encode("utf-8")
            )
            response, buffer = receive_message(client, buffer)
            if response is None:
                print("[SERVER DISCONNECTED]")
                break
            print("\nAI Assistant:", response["response"], "\n")
            if message.lower() == "exit":
                break
    except ConnectionRefusedError:
        print("[ERROR] Server is not running.")
    except json.JSONDecodeError:
        print("[ERROR] Invalid response received from server.")
    except (OSError, ValueError) as error:
        print(f"[ERROR] {error}")
    finally:
        client.close()
        print("[CLIENT] Connection closed.")

if __name__ == "__main__":
    start_client()
