"""Offline receiver lifecycle checks. Run with python test_receiver.py on Windows."""
import ctypes
import logging
import unittest
from unittest.mock import Mock, patch, call

import hidpp
import t650d
import winhid
from t650d import Pad


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.api.CreateEventW.side_effect = (101, 102)
        self.api.GetOverlappedResult.return_value = True
        self.api.WaitForSingleObject.return_value = winhid.WAIT_TIMEOUT
        self.api.WriteFile.return_value = self.api.ReadFile.return_value = False
        for replacement in (patch.object(winhid, "kernel32", self.api),
                            patch.object(winhid, "_open", return_value=100),
                            patch.object(ctypes, "get_last_error", return_value=997)):
            replacement.start()
            self.addCleanup(replacement.stop)
        self.dev = winhid.HidDevice("receiver", 20, 20)
        self.addCleanup(self.dev.close)

    def test_write_timeout_drains_same_operation(self):
        with self.assertRaises(TimeoutError):
            self.dev.write(b"test")
        cancel = self.api.CancelIoEx.call_args.args
        result = self.api.GetOverlappedResult.call_args.args
        self.assertIs(cancel[1]._obj, self.api.WriteFile.call_args.args[-1]._obj)
        self.assertIs(result[1]._obj, cancel[1]._obj)
        self.assertTrue(result[-1])
        self.assertEqual([c[0] for c in self.api.mock_calls][-2:],
                         ["CancelIoEx", "GetOverlappedResult"])

    def test_failed_and_short_completions(self):
        self.api.WaitForSingleObject.return_value = 0
        self.api.GetOverlappedResult.return_value = False
        with self.assertRaises(OSError):
            self.dev.write(b"x")
        self.api.GetOverlappedResult.return_value = True
        with self.assertRaisesRegex(OSError, "short HID write"):
            self.dev.write(b"x")

    def test_pending_read_survives_timeout_and_drains_before_close(self):
        self.assertIsNone(self.dev.read(0))
        self.assertIsNone(self.dev.read(0))
        self.api.ReadFile.assert_called_once()
        self.dev.close()
        self.dev.close()
        self.assertEqual([c[0] for c in self.api.mock_calls][-5:],
                         ["CancelIoEx", "GetOverlappedResult", "CloseHandle", "CloseHandle", "CloseHandle"])
        self.assertEqual(self.api.CloseHandle.call_args_list, [call(101), call(102), call(100)])

    def test_partial_open(self):
        self.api.CreateEventW.side_effect = (201, 0)
        with self.assertRaises(OSError):
            winhid.HidDevice("receiver", 20, 20)
        self.assertEqual(self.api.CloseHandle.call_args_list, [call(201), call(100)])

    def test_receiver_absent_after_health_check_deadline(self):
        # First enumeration succeeds. At the next loop the receiver handles
        # have died and Windows no longer lists the receiver.
        receiver = Mock(io_error=True)
        receiver.find_device.return_value = (1, "T650")
        receiver.feature_index.return_value = 15
        info = bytes.fromhex("0b10093c0000000001000000000258")
        receiver.request.side_effect = [info, b""]
        kernel = Mock()
        kernel.CreateEventW.return_value = 123
        clock = Mock()
        clock.monotonic.side_effect = [0, 31, 31, 31]
        kernel.WaitForSingleObject.side_effect = [winhid.WAIT_TIMEOUT, 0]
        frames = Mock()
        frames.get.return_value = (31, {}, False)
        with patch.object(t650d.sys, "argv", ["t650d.py"]), \
                patch.object(t650d, "kernel32", kernel), \
                patch.object(t650d.ctypes, "WinDLL"), \
                patch.object(t650d.ctypes, "get_last_error", return_value=0), \
                patch.object(t650d, "setpoint_running", return_value=False), \
                patch.object(t650d, "Engine", return_value=Mock(fingers={})), \
                patch.object(t650d.logging, "FileHandler"), \
                patch.object(t650d.logging, "basicConfig"), \
                patch.object(t650d, "queue", Mock(Queue=Mock(return_value=frames))), \
                patch.object(t650d, "time", clock), \
                patch.object(t650d, "Receiver", side_effect=[receiver, RuntimeError("receiver absent")]):
            t650d.main()
        receiver.close.assert_called_once()
        self.assertEqual(receiver.request.call_args_list, [call(1, 15, 0), call(1, 15, 2, b"\x05")])

    def test_disconnect_discards_partial_contacts(self):
        frames = Mock()
        pad = Pad(frames, logging.getLogger())
        pad.idx, pad.fi = 1, 15
        packet = bytearray(20)
        packet[:4] = (17, 1, 15, 0)
        packet[8], packet[12], packet[19] = 64, 16, 3
        pad._on_report(packet)
        self.assertIn(1, pad._pending)
        pad._on_report(bytes([16, 1, 65, 0, 64, 0, 0]))
        packet[12], packet[19] = 33, 1
        pad._on_report(packet)
        self.assertEqual(set(frames.call_args.args[1]), {2})


if __name__ == "__main__":
    unittest.main()
