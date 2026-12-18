"""Обёртка над serial.Serial, сохраняющая обмены в лог-файл."""

import datetime
import pickle
import shutil
from pathlib import Path

from serial import *


class SerialMessageLog:
    """Класс, содержащий объект лога."""

    def __init__(self, data: bytes, *, direction: bool):
        """Конструктор.

        :param data: данные в виде bytes
        :param direction: направление пересылки, False - recv (read), True - send (write)
        """
        self.datetime = datetime.datetime.now()
        self.data = data
        self.direction = direction

    @classmethod
    def __getnewargs__(cls):
        return "datetime", "data", "direction"

    def __repr__(self):
        return "{0} [{1}]: {2}".format(
            self.datetime, "WRITE" if self.direction else "READ", self.data
        )


class SerialLog(Serial):
    """Класс - обёртка над serial.Serial, сохраняющая обмены в файл логов."""

    try:  # импортирование окружения исполняемого скрипта для сохранения логов
        from __main__ import __file__ as _MAIN_SCRIPT_PATH
    except ImportError:
        _MAIN_SCRIPT_PATH = ""

    def __init__(self, *args, **kwargs):
        """Конструктор - обёртка вокруг конструктора Serial."""
        self._msg_logs = []
        super().__init__(*args, **kwargs)

    def write(self, data):
        """Записать в последовательный порт."""
        self._msg_logs.append(SerialMessageLog(data, direction=True))  # WRITE
        super().write(data)

    def read(self, size=1):
        """Читать данные заданного размера из последовательного порта."""
        data = super().read(size=size)
        if data:
            self._msg_logs.append(SerialMessageLog(data, direction=False))  # READ
        return data

    def close(self, result=7):
        """Закрыть последовательный порт и вызвать сохранение логов."""
        try:
            self.save_logs(result)
        except Exception as e:
            print("<Warning> Can't save serial log: [{0}]".format(e))
            self._msg_logs.clear()
        super().close()

    def save_logs(self, result):
        """Сохранить логи."""
        if not self._msg_logs:
            return

        data_log_dir = Path(__file__).parent / "data_logs"

        free_space_gb = shutil.disk_usage(data_log_dir)[2] / 1024 / 1024 / 1024
        if free_space_gb < 1:
            raise ValueError("Free space < 1 GB")

        data_log_dir.mkdir(exist_ok=True)
        start_sys_time = datetime.datetime.now()  # Получить текущее время

        if SerialLog._MAIN_SCRIPT_PATH:
            script_name = Path(SerialLog._MAIN_SCRIPT_PATH).name.rstrip(".py")
        else:
            script_name = "UNKNOWN"

        logger_file_name = "{0}_{1}_{2}.pickle".format(
            script_name, result, start_sys_time.strftime("%Y_%m_%d_%H_%M_%S")
        )
        logger_file_path = data_log_dir / logger_file_name

        with logger_file_path.open("wb") as logger_file:
            pickle.dump(self._msg_logs, logger_file)

        self._msg_logs.clear()
