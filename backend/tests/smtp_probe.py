"""Private real SMTP fault receiver. Never retains or prints message contents."""
import socketserver
import threading


class SMTPProbe:
    def __init__(self, pause=False):
        self.received = threading.Event()
        self.release = threading.Event()
        self.accepted = 0
        self.lock = threading.Lock()
        probe = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                try:
                    self.wfile.write(b"220 private-test-receiver\r\n")
                    while line := self.rfile.readline(16384):
                        command = line.split(b" ", 1)[0].strip().upper()
                        if command in {b"EHLO", b"HELO", b"MAIL", b"RCPT", b"RSET", b"NOOP"}:
                            self.wfile.write(b"250 OK\r\n")
                        elif command == b"DATA":
                            self.wfile.write(b"354 Send data\r\n")
                            while True:
                                part = self.rfile.readline(16384)
                                if not part:
                                    return
                                if part == b".\r\n":
                                    break
                            with probe.lock:
                                probe.accepted += 1
                            probe.received.set()
                            if pause:
                                probe.release.wait(timeout=15)
                            self.wfile.write(b"250 Accepted\r\n")
                        elif command == b"QUIT":
                            self.wfile.write(b"221 Bye\r\n")
                            return
                        else:
                            self.wfile.write(b"500 Unsupported\r\n")
                except (BrokenPipeError, ConnectionResetError, TimeoutError):
                    return

        class Server(socketserver.ThreadingTCPServer):
            daemon_threads = True
            allow_reuse_address = True

        self.server = Server(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.release.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
