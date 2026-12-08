"""List connected USB devices and their basic descriptors using PyUSB."""
from __future__ import annotations

import sys
from collections.abc import Callable

import libusb_package
from usb import core

backend = libusb_package.get_libusb1_backend()
devices = list(core.find(find_all=True, backend=backend) or ())


USB_CLASS_NAMES = {
    0x00: "класс определяется интерфейсами",
    0x01: "аудиоустройство",
    0x02: "устройство связи",
    0x03: "устройство ввода (HID)",
    0x05: "физическое устройство",
    0x06: "устройство обработки изображений",
    0x07: "принтер",
    0x08: "устройство хранения данных",
    0x09: "USB-концентратор",
    0x0A: "устройство передачи данных",
    0x0B: "смарт-карта",
    0x0D: "устройство защиты содержимого",
    0x0E: "видеоустройство",
    0x0F: "медицинское устройство",
    0x10: "аудио- и видеоустройство",
    0x11: "устройство Billboard",
    0x12: "мост USB Type-C",
    0xDC: "диагностическое устройство",
    0xE0: "беспроводной контроллер",
    0xEF: "специальный класс (Miscellaneous)",
    0xFE: "устройство специального назначения",
    0xFF: "класс производителя",
}


def read_string_descriptor(
    index: int, value: Callable[[], str | None]
) -> str:
    if not index:
        return "не указано"

    try:
        return value() or "не указано"
    except (core.USBError, ValueError) as error:
        return f"недоступно ({error})"


def main() -> int:
    try:
        from usb import core
    except ImportError:
        print(
            "Ошибка: PyUSB не установлена. Установите зависимость: "
            "python3 -m pip install pyusb",
            file=sys.stderr,
        )
        return 1

    try:
        devices = list(core.find(find_all=True) or ())
    except core.NoBackendError:
        print(
            "Ошибка: не найден backend libusb. Установите libusb для вашей ОС.",
            file=sys.stderr,
        )
        return 1

    if not devices:
        print("USB-устройства не найдены.")
        return 0

    print(f"Найдено USB-устройств: {len(devices)}\n")
    for number, device in enumerate(devices, start=1):
        manufacturer = read_string_descriptor(
            getattr(device, "iManufacturer"),
            lambda: getattr(device, "manufacturer"),
        )
        product = read_string_descriptor(
            getattr(device, "iProduct"),
            lambda: getattr(device, "product"),
        )
        serial_number = read_string_descriptor(
            device.iSerialNumber, lambda: device.serial_number
        )
        device_class = USB_CLASS_NAMES.get(
            device.bDeviceClass, "неизвестный класс"
        )

        print(f"Устройство {number}")
        print(f"  Название:       {product}")
        print(f"  Производитель:  {manufacturer}")
        print(f"  Класс:          {device_class} (0x{device.bDeviceClass:02X})")
        print(
            f"  Идентификатор:  VID 0x{device.idVendor:04X}, "
            f"PID 0x{device.idProduct:04X}"
        )
        print(f"  Серийный номер: {serial_number}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())