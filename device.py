"""Виртуальное устройство"""

import os
import time

import serial
from dotenv import load_dotenv
from serial.serialutil import SerialException

load_dotenv()
ser = serial.Serial()

commands = {
    "testfc": (3, "Test <Success>\n"),
    "": (0, "Redboot>"),
    "testrk": (2, "Test <Failed>\n"),
    "help": (0, "testrk - Test RK\n" "testfc - Test FC\n"),
}


def connect_com():
    """Открытие COM-порта"""
    ser.port = os.getenv("COM_PORT_DEVICE")
    ser.baudrate = int(os.getenv("COM_BAUDRATE"))
    ser.timeout = int(os.getenv("COM_TIMEOUT"))
    ser.open()
    print(f"Порт открыт {ser.portstr}")


def write_com(text):
    """Отправка в порт"""
    ser.write(text.encode("utf-8"))
    # print(text)


def read_com():
    """Чтение порта"""
    data = ser.readline()
    if data:
        text = data.decode("utf-8")
        # print(text.strip())
        return text.strip()
    return None


def disconnect_com():
    """Закритие COM-порта"""
    if ser.is_open:
        ser.close()
        print(f"Порт закрыт {ser.portstr}")
    else:
        print("Порт не был открыт")


def device():
    try:
        connect_com()
        while True:
            uinput = read_com()
            if uinput is None:
                continue
            elif uinput == "exit":
                break
            else:
                entry = commands.get(uinput)
                if entry is None:
                    write_com("unknown command\n")
                    continue
                else:
                    delay, response = entry
                    time.sleep(delay)
                    write_com(response)

    except KeyboardInterrupt:
        print(f'\n{"_" * 10} Принудительное закрытие {"_" * 10}')
    except SerialException as e:
        print(e)
    finally:
        disconnect_com()


device()
