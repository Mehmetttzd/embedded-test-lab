import socket
import threading
import time
import random


HOST = "127.0.0.1"
PORT = 9999


class DeviceState:
    def __init__(self):
        self.mode = "NORMAL"   # NORMAL | SAFE
        self.err = 0
        self.running = True

    def read_temp(self) -> float:
        # Simulated sensor reading (SAFE mode tighter range)
        if self.mode == "SAFE":
            return round(random.uniform(20.0, 30.0), 1)
        return round(random.uniform(-10.0, 60.0), 1)


def handle_client(conn: socket.socket, addr, state: DeviceState):
    conn.settimeout(1.0)
    with conn:
        conn.sendall(b"STATUS=OK\n")
        while state.running:
            # Periodically stream data like a firmware log
            temp = state.read_temp()
            msg = f"TEMP={temp}\nERR={state.err}\n"
            conn.sendall(msg.encode("utf-8"))

            # Check if client sent a command
            try:
                data = conn.recv(4096)
                if data:
                    cmd = data.decode("utf-8", errors="ignore").strip()
                    response = process_command(cmd, state)
                    conn.sendall((response + "\n").encode("utf-8"))
            except socket.timeout:
                pass

            time.sleep(0.5)


def process_command(cmd: str, state: DeviceState) -> str:
    # Simple command protocol (very typical in embedded testing)
    if cmd == "PING":
        return "PONG"
    if cmd == "READ_TEMP":
        return f"TEMP={state.read_temp()}"
    if cmd.startswith("SET_MODE"):
        parts = cmd.split()
        if len(parts) == 2 and parts[1] in {"NORMAL", "SAFE"}:
            state.mode = parts[1]
            return f"MODE={state.mode}"
        return "ERR=BAD_MODE"
    if cmd == "RESET":
        state.mode = "NORMAL"
        state.err = 0
        return "RESET=OK"
    if cmd == "STOP":
        state.running = False
        return "STOP=OK"
    return "ERR=UNKNOWN_CMD"


def main():
    state = DeviceState()
    print(f"[device_sim] Starting on {HOST}:{PORT}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(5)        # allow multiple connections
        s.settimeout(0.5)  # so we can check state.running periodically

        while state.running:
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue

            print(f"[device_sim] Client connected: {addr}")
            t = threading.Thread(target=handle_client, args=(conn, addr, state), daemon=True)
            t.start()

        print("[device_sim] Shutting down")


if __name__ == "__main__":
    main()
