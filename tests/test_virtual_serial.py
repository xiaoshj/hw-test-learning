import os
import pty
import threading
import time

from drivers.serial_driver import SerialDriver


class VirtualBoardThread:
    def __init__(self, master_fd):
        self.master_fd = master_fd
        self.led = False
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        buf = b""
        while self.running:
            try:
                data = os.read(self.master_fd, 1024)
            except OSError:
                break
            if not data:
                time.sleep(0.01)
                continue
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                cmd = line.decode(errors="replace").strip()
                os.write(self.master_fd, (self._handle(cmd) + "\n").encode())

    def _handle(self, cmd):
        if cmd == "LED ON":
            self.led = True
            return "OK LED=ON"
        if cmd == "LED OFF":
            self.led = False
            return "OK LED=OFF"
        if cmd == "STATUS?":
            state = "ON" if self.led else "OFF"
            return f"OK VER=1.2.3 LED={state}"
        if cmd == "RESET":
            self.led = False
            return "OK RESET"
        return "ERR UNKNOWN_CMD"

    def stop(self):
        self.running = False


def test_virtual_serial_roundtrip():
    master_fd, slave_fd = pty.openpty()
    slave_name = os.ttyname(slave_fd)

    board = VirtualBoardThread(master_fd)
    driver = SerialDriver(slave_name, 115200, timeout=1.0)

    try:
        driver.send_line("STATUS?")
        assert driver.read_line() == "OK VER=1.2.3 LED=OFF"

        driver.send_line("LED ON")
        assert driver.read_line() == "OK LED=ON"

        driver.send_line("STATUS?")
        assert driver.read_line() == "OK VER=1.2.3 LED=ON"

        driver.send_line("UNKNOWN")
        assert driver.read_line() == "ERR UNKNOWN_CMD"
    finally:
        driver.close()
        board.stop()
        os.close(master_fd)
        os.close(slave_fd)
