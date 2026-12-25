import sys
import time
import serial

port = sys.argv[1]
ser = serial.Serial(port, 115200, timeout=0.5)

led = False
version = "1.2.3"

while True:
    raw = ser.readline()
    if not raw:
        continue
    cmd = raw.decode(errors="replace").strip()

    if cmd == "LED ON":
        led = True
        resp = "OK LED=ON"
    elif cmd == "LED OFF":
        led = False
        resp = "OK LED=OFF"
    elif cmd == "STATUS?":
        resp = f"OK VER={version} LED={'ON' if led else 'OFF'}"
    elif cmd == "RESET":
        led = False
        resp = "OK RESET"
    else:
        resp = "ERR UNKNOWN_CMD"

    ser.write((resp + "\n").encode())
    ser.flush()
