"""Gesture-only Windows Precision Touchpad injection for two T650 contacts."""
import ctypes
from ctypes import wintypes as wt

from touch import POINTER_TOUCH_INFO, POINTER_FLAG_INCONTACT, POINTER_FLAG_INRANGE, user32

PT_TOUCHPAD = 5
POINTER_FLAG_CONFIDENCE = 0x4000
POINTER_FEEDBACK_NONE = 3
SDCO_PHYSICAL_SIZE = 1
SDCO_TOUCHPAD_GESTURE_ONLY = 2
TA_INERTIA_STOP = 9


class DeviceParams(ctypes.Structure):
    _fields_ = [("pointerType", wt.DWORD), ("maxCount", wt.DWORD), ("feedbackMode", wt.DWORD),
                ("hMonitor", wt.HANDLE), ("deviceWidth", wt.DWORD), ("deviceHeight", wt.DWORD),
                ("options", wt.DWORD)]


class PointerTypeInfo(ctypes.Structure):
    # touchInfo is the largest member of the Windows POINTER_TYPE_INFO union.
    _fields_ = [("type", wt.DWORD), ("touchInfo", POINTER_TOUCH_INFO)]


class NativeTouchpad:
    def __init__(self, upmm, width, height):
        self.scale = 100 / upmm  # T650 units to hundredths of a millimetre
        self.contacts = {}
        self.width, self.height = round(width * self.scale), round(height * self.scale)
        params = DeviceParams(PT_TOUCHPAD, 2, POINTER_FEEDBACK_NONE, None,
                              self.width, self.height, SDCO_PHYSICAL_SIZE | SDCO_TOUCHPAD_GESTURE_ONLY)
        # Resolve the newer APIs only when this mode is requested.
        user32.CreateSyntheticPointerDevice2.argtypes = [ctypes.POINTER(DeviceParams)]
        user32.CreateSyntheticPointerDevice2.restype = wt.HANDLE
        user32.InjectSyntheticPointerInput.argtypes = [wt.HANDLE, ctypes.POINTER(PointerTypeInfo), wt.UINT]
        user32.InjectTouchpadAction.argtypes = [wt.HANDLE, wt.UINT]
        user32.DestroySyntheticPointerDevice.argtypes = [wt.HANDLE]
        user32.DestroySyntheticPointerDevice.restype = None
        self.handle = user32.CreateSyntheticPointerDevice2(ctypes.byref(params))
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())

    def _send(self, now, contacts, touching):
        frame = (PointerTypeInfo * len(contacts))()
        for idx, (_, (x, y)) in enumerate(sorted(contacts.items())):
            frame[idx].type = PT_TOUCHPAD
            info = frame[idx].touchInfo.pointerInfo
            info.pointerId = idx
            info.ptHimetricLocation.x = min(self.width - 1, max(0, round(x * self.scale)))
            info.ptHimetricLocation.y = min(self.height - 1, max(0, round(y * self.scale)))
            info.pointerFlags = POINTER_FLAG_CONFIDENCE
            if touching:
                info.pointerFlags |= POINTER_FLAG_INRANGE | POINTER_FLAG_INCONTACT
            info.dwTime = int(now * 1000) & 0xffffffff
        if not user32.InjectSyntheticPointerInput(self.handle, frame, len(frame)):
            raise ctypes.WinError(ctypes.get_last_error())

    def frame(self, now, contacts, inertia):
        if self.contacts and self.contacts.keys() != contacts.keys():
            self._send(now, self.contacts, False)
            self.contacts = {}
            if not inertia and not user32.InjectTouchpadAction(self.handle, TA_INERTIA_STOP):
                raise ctypes.WinError(ctypes.get_last_error())
        if contacts:
            self._send(now, contacts, True)
        self.contacts = contacts

    def close(self):
        if self.handle:
            user32.DestroySyntheticPointerDevice(self.handle)
            self.handle = None
