"""TCP server for the Streamlit admission chatbot."""
import socket
import threading

from backend.config import TCP_HOST, TCP_PORT
from backend.client_handler import create_client_thread, get_active_client_count, shutdown_clients


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((TCP_HOST, TCP_PORT))
    server.listen(20)
    server.settimeout(1.0)
    threads = []
    print(f"[SERVER STARTED] Listening on {TCP_HOST}:{TCP_PORT}", flush=True)
    print("[SERVER] Waiting for Streamlit clients...", flush=True)
    try:
        while True:
            try:
                client_socket, address = server.accept()
            except socket.timeout:
                continue
            thread = create_client_thread(client_socket, address)
            threads.append(thread)
            threads = [item for item in threads if item.is_alive()]
            print(f"[SERVER] Active clients: {get_active_client_count()} | threads: {len(threads)}", flush=True)
    except KeyboardInterrupt:
        print("\n[SERVER] Shutdown requested.", flush=True)
    finally:
        shutdown_clients()
        server.close()
        for thread in threads:
            thread.join(timeout=2)
        print("[SERVER] Stopped.", flush=True)


if __name__ == "__main__":
    start_server()
