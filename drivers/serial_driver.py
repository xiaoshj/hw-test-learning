import serial


class SerialDriver:
    """真实串口驱动：以后有板子时用这个"""

    def __init__(self, port, baudrate=115200, timeout=1.0):
        self.ser = serial.Serial(port, baudrate=baudrate, timeout=timeout)

    def send_line(self, cmd: str):
        self.ser.write((cmd + "\n").encode())

    def read_line(self):
        raw = self.ser.readline()
        if not raw:
            return None
        return raw.decode(errors="replace").strip()

    def close(self):
        self.ser.close()
