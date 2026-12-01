"""Reusable newline-delimited JSON TCP client for Streamlit."""
import json
import socket

from backend.config import TCP_HOST, TCP_PORT


class AdmissionTCPClient:
    def __init__(self, host=TCP_HOST, port=TCP_PORT, timeout=180):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.sock = None
        self.buffer = b""

    @property
    def connected(self):
        return self.sock is not None

    def connect(self):
        if self.sock is not None:
            return
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect((self.host, self.port))
        self.sock = sock
        self.buffer = b""

    def _receive_json_line(self):
        while b"\n" not in self.buffer:
            data = self.sock.recv(4096)
            if not data:
                raise ConnectionError("TCP server closed the connection.")
            self.buffer += data
            if len(self.buffer) > 2 * 1024 * 1024:
                raise ValueError("Server response exceeded the allowed size.")
        raw, _, self.buffer = self.buffer.partition(b"\n")
        return json.loads(raw.decode("utf-8"))

    def send(self, message):
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")
        self.connect()
        self.sock.sendall((message.strip() + "\n").encode("utf-8"))
        result = self._receive_json_line()
        if not isinstance(result, dict) or "response" not in result:
            raise ValueError("Invalid response from TCP server.")
        return result

    def close(self):
        if self.sock is not None:
            try:
                self.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None
        self.buffer = b""
