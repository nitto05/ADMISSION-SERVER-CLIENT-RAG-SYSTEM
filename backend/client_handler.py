"""Thread-per-client TCP handler. Each connection owns its chat history."""
import json
import threading

from backend.groq_engine import generate_ai_response

active_clients = {}
clients_lock = threading.Lock()
log_lock = threading.Lock()
MAX_BUFFER_SIZE = 65536
MAX_HISTORY_MESSAGES = 12


def log(message):
    with log_lock:
        print(message, flush=True)


def send_json(sock, payload):
    raw = json.dumps(payload, ensure_ascii=False) + "\n"
    sock.sendall(raw.encode("utf-8"))


def handle_client(client_socket, client_address):
    thread_name = threading.current_thread().name
    history = []
    with clients_lock:
        active_clients[client_socket] = client_address
    log(f"[CONNECTED] {client_address} | {thread_name} | active={len(active_clients)}")
    buffer = b""
    try:
        while True:
            data = client_socket.recv(4096)
            if not data:
                break
            buffer += data
            if len(buffer) > MAX_BUFFER_SIZE:
                send_json(client_socket, {"response": "Message too large.", "sources": [], "error": True})
                break
            while b"\n" in buffer:
                raw, _, buffer = buffer.partition(b"\n")
                if not raw.strip():
                    continue
                try:
                    message = raw.decode("utf-8").strip()
                except UnicodeDecodeError:
                    send_json(client_socket, {"response": "Invalid UTF-8 message.", "sources": [], "error": True})
                    continue
                if message.lower() == "exit":
                    send_json(client_socket, {"response": "Goodbye! Connection closed.", "sources": []})
                    return
                if message == "__RESET_CONVERSATION__":
                    history.clear()
                    send_json(client_socket, {"response": "Conversation context reset.", "sources": []})
                    continue
                if len(message) > 4000:
                    send_json(client_socket, {"response": "Please keep your question under 4000 characters.", "sources": [], "error": True})
                    continue

                log(f"[{thread_name}] Student: {message[:160]}")
                result = generate_ai_response(message, history)
                answer = result.get("response", "Sorry, no response was generated.")
                history.extend([
                    {"role": "user", "content": message},
                    {"role": "assistant", "content": answer},
                ])
                history[:] = history[-MAX_HISTORY_MESSAGES:]
                send_json(client_socket, result)
    except (ConnectionError, OSError) as exc:
        log(f"[CLIENT ERROR] {client_address}: {exc}")
    finally:
        with clients_lock:
            active_clients.pop(client_socket, None)
            count = len(active_clients)
        try:
            client_socket.close()
        except OSError:
            pass
        log(f"[DISCONNECTED] {client_address} | active={count}")


def create_client_thread(client_socket, client_address):
    thread = threading.Thread(
        target=handle_client,
        args=(client_socket, client_address),
        name=f"Client-{client_address[1]}",
        daemon=True,
    )
    thread.start()
    return thread


def get_active_client_count():
    with clients_lock:
        return len(active_clients)


def shutdown_clients():
    with clients_lock:
        clients = list(active_clients)
    for sock in clients:
        try:
            sock.shutdown(2)
        except OSError:
            pass
        try:
            sock.close()
        except OSError:
            pass
