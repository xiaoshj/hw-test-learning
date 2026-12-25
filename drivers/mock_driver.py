class MockBoard:
    """假装自己是块固件板子，维护简单状态"""

    def __init__(self):
        self.led = False
        self.version = "1.2.3"

    def handle(self, cmd: str) -> str:
        cmd = cmd.strip()

        if cmd == "LED ON":
            self.led = True
            return "OK LED=ON"

        if cmd == "LED OFF":
            self.led = False
            return "OK LED=OFF"

        if cmd == "STATUS?":
            state = "ON" if self.led else "OFF"
            return f"OK VER={self.version} LED={state}"

        if cmd == "RESET":
            self.led = False
            return "OK RESET"

        return "ERR UNKNOWN_CMD"


class MockSerialDriver:
    """和 SerialDriver 接口一致，但不碰真实硬件"""

    def __init__(self):
        self.board = MockBoard()
        self._rx = []
        self.fail_next = False
        self.closed = False

    def send_line(self, cmd: str):
        if self.fail_next:
            self.fail_next = False
            self._rx.append(None)   # 模拟无响应/超时
            return
        self._rx.append(self.board.handle(cmd))

    def read_line(self):
        if not self._rx:
            return None
        return self._rx.pop(0)

    def close(self):
        self.closed = True
