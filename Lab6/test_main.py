import contextlib
import io
import sys
import types
import unittest
from unittest.mock import patch

from main import main


class USBError(Exception):
    pass


class FakeCore:
    USBError = USBError
    NoBackendError = type("NoBackendError", (Exception,), {})

    def __init__(self, devices):
        self.devices = devices

    def find(self, *, find_all):
        assert find_all is True
        return self.devices


class Device:
    def __init__(self, device_class, vendor_id, product_id, serial_index, serial):
        self.bDeviceClass = device_class
        self.idVendor = vendor_id
        self.idProduct = product_id
        self.iSerialNumber = serial_index
        self._serial_number = serial

    @property
    def serial_number(self):
        return self._serial_number


class InaccessibleSerialDevice(Device):
    @property
    def serial_number(self):
        raise USBError("access denied")


class USBListingTests(unittest.TestCase):
    def run_with_core(self, core):
        usb_module = types.ModuleType("usb")
        usb_module.core = core
        output = io.StringIO()
        errors = io.StringIO()
        with (
            patch.dict(sys.modules, {"usb": usb_module, "usb.core": core}),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(errors),
        ):
            result = main()
        return result, output.getvalue(), errors.getvalue()

    def test_lists_device_descriptors_and_continues_after_serial_error(self):
        core = FakeCore(
            [
                Device(0x08, 0x046D, 0xC534, 1, "SERIAL-1"),
                InaccessibleSerialDevice(0x03, 0x1234, 0xABCD, 1, None),
                Device(0x00, 0x1D6B, 0x0002, 0, None),
            ]
        )

        result, output, errors = self.run_with_core(core)

        self.assertEqual(result, 0)
        self.assertIn("0x08", output)
        self.assertIn("0x046D", output)
        self.assertIn("0xC534", output)
        self.assertIn("SERIAL-1", output)
        self.assertIn("недоступен (access denied)", output)
        self.assertIn("0x1D6B", output)
        self.assertIn("не указан", output)
        self.assertEqual(errors, "")

    def test_reports_when_no_usb_devices_are_found(self):
        result, output, errors = self.run_with_core(FakeCore([]))

        self.assertEqual(result, 0)
        self.assertIn("USB-устройства не найдены", output)
        self.assertEqual(errors, "")