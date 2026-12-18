import os
import time

from dotenv import load_dotenv
from serial.serialutil import SerialException

import serial_log

ser = serial_log.SerialLog()

load_dotenv()


def connect_com():
    """Открытие COM-порта"""
    ser.port = os.getenv("COM_PORT_TERMINAL")
    ser.baudrate = int(os.getenv("COM_BAUDRATE"))
    ser.timeout = int(os.getenv("COM_TIMEOUT"))
    ser.open()
    print(f"Порт открыт {ser.portstr}")


def read_com(attempts=1):
    """Чтение порта"""
    timeout_orig = ser.timeout
    for _ in range(attempts):
        data = ser.readline()
        if data:
            text = data.decode("utf-8")
            while True:
                ser.timeout = 0.1
                more_data = ser.readline()
                if not more_data:
                    ser.timeout = timeout_orig
                    break
                else:
                    text += more_data.decode("utf-8")
            return text
        continue
    return None


def write_com(text):
    """Отправка в порт"""
    ser.write((text + "\n").encode("utf-8"))


def disconnect_com():
    """Закритие COM-порта"""
    if ser.is_open:
        ser.close()
        print(f"Порт закрыт {ser.portstr}")
    else:
        print("Порт не был открыт")


def main():
    try:
        connect_com()
        while True:
            uinput = input("Redboot>").lower().strip()
            if not uinput:
                write_com(uinput)
                time.sleep(0.05)
                ser.read(ser.in_waiting)  # выгрузить из очереди
                continue
            elif uinput == "exit":
                write_com(uinput)
                break
            else:
                write_com(uinput)
                result = read_com(6)  # Указать задержку на чтетие
                if result == "unknown command\n":
                    print(result)
                    continue
                elif result is None:
                    print("__timeout__")
                    continue
                print(result)

    except KeyboardInterrupt:
        print(f'\n{"_" * 10} Принудительное закрытие {"_" * 10}')
    except SerialException as e:
        print(e)
    finally:
        disconnect_com()


main()
