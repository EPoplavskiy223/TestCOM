import os
import pickle
import time
from pprint import pprint

import serial
from dotenv import load_dotenv
from serial.serialutil import SerialException

load_dotenv()
ser = serial.Serial()

current_request = None
current_answer = ""
delay = 0
commands = {}

with open("data_logs/terminal_7_2026_12_04_06_37_55.pickle", "rb") as file:
    data_pickle = pickle.load(file)

    for i in data_pickle:

        if i.direction:

            current_request = i.data.decode("utf-8").strip()
            current_request_time = i.datetime
            current_answer = ""
            delay = 0

        else:
            q = i.data.decode("utf-8")
            current_answer += q
            current_answer_time = i.datetime

            delay = round(
                (current_answer_time - current_request_time).total_seconds(), 1
            )

        commands[current_request] = delay, current_answer

    # pprint(commands)


"""Виртуальное устройство"""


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
