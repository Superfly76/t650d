# t650d: Logitech T650 touchpad driver for Windows (SetPoint replacement)

**t650d** is a small open-source Windows driver for the **Logitech T650 Wireless Rechargeable
Touchpad**. It replaces Logitech SetPoint and gives the pad smooth, linear two-finger scrolling
with inertia, pinch-to-zoom and multi-finger gestures.

It runs entirely in user mode. You don't need a kernel driver, driver signing or admin rights,
and nothing has to be installed with pip. It is under 2,000 lines of plain Python using `ctypes`, tests and diagnostic tools included.

[中文说明](#中文说明)

## Supported hardware

| | |
|---|---|
| Device | **Logitech T650** Wireless Rechargeable Touchpad (HID++ name `Rechargeable Touchpad T650`, Unifying WPID `0x4101`) |
| Connection | Logitech **Unifying receiver** (USB `046D:C52B`) |
| OS | Windows 10 / 11 (tested on Windows 11 build 26200) |
| Python | 3.9+ (tested on 3.12), standard library only |

Other setups are untested:

- **T651** (the Bluetooth version for Mac) uses a different transport.
- Other Logitech touchpads that expose HID++ feature `0x6100` may work if you change the
  device-name match in `t650d.py` (`find_device("T650")`).

## Why

SetPoint 6.x is abandoned. With it, the T650 scrolls in coarse, stepped mouse-wheel notches
(120 units each). Two-finger scrolling feels stiff and "one notch at a time". The pad itself
reports raw finger positions at about 100 Hz, so a better gesture engine can make it feel
like a modern precision touchpad.

## Features

| Gesture | Action |
|---|---|
| 1 finger move | Pointer, with a speed curve that has a low-speed precision zone and smooth acceleration; speed is measured over a 50 ms window |
| 1 finger tap / double tap | Left click / double click |
| Tap, then touch again and move | Tap-and-drag |
| 2 finger tap | Right click |
| 3 finger tap | Middle click |
| Physical press | Clickfinger: 1/2/3 fingers = left/right/middle; the lower-right corner = right; press and move = drag |
| 2 finger slide | **Linear hi-res scrolling** (fractions of a wheel notch), axis lock with auto-unlock |
| 2 finger flick | **Inertia (momentum)**; a quick re-flick adds speed; a touch stops it without clicking |
| Pinch | **Smooth, linear zoom** around the cursor (injected two-contact touch pinch); falls back to hi-res Ctrl+wheel |
| 3 finger up / down | Task view (Win+Tab) / show desktop (Win+D) |
| 3 finger left / right | Window switcher (Alt+Tab). Keep the fingers down and slide further to step through windows; lift to pick |
| 4 finger up / down / left / right | Configurable: bring an app's window to the front, minimise it if it is already in front, or launch it if it is closed |

Under the hood, borrowed from mature touchpad stacks (libinput, macOS, Windows Precision Touchpad):

- The first motion after a finger lands is dropped, because the contact is still settling.
- A thumb resting in the bottom zone is detected by the time gap between finger landings and
  ignored for motion and for counting fingers.
- The small pointer jiggle caused by pressing the pad is undone, and the pointer is frozen for
  70 ms around each press and release.
- Momentum survives fingers lifting one after the other.
- Scroll output goes through a 10 ms pacer, so uneven USB report timing does not turn into
  uneven scrolling.
- Wheel deltas are never exact multiples of 120, so apps treat them as precise.
- A 1 ms timer resolution keeps momentum smooth.
- If the pad sleeps, reconnects, or the receiver is unplugged, the driver takes the pad over
  again automatically.
- The scroll direction and the tap settings follow your Windows Precision Touchpad settings.

## How it works

```
T650 --(Unifying)--> receiver --HID++ 2.0 long reports (usage page FF00)--> t650d
   feature 0x6100 "TouchPad Raw XY": set raw report state 0x05
   -> per-frame finger contacts (id, x, y), plus the button bit
   -> gesture engine (engine.py)
   -> SendInput (pointer, buttons, hi-res wheel, keys) / InjectTouchInput (pinch)
```

On exit, t650d puts the pad back into native firmware mode (raw report state `0x00`), so the pad
keeps working as a basic mouse when the driver is not running.

## Install

1. **Uninstall Logitech SetPoint**, or at least quit it. If both run, they fight over the pad.
2. **Unplug the Unifying receiver and plug it back in.** Uninstalling SetPoint also removes
   Logitech's driver for the receiver's HID++ interface (`MI_02`). Replugging lets Windows bind
   its built-in HID driver. Until you do this, t650d logs `no Logitech HID++ long-report collection found`.
3. Get the code and install autostart:

   ```powershell
   git clone https://github.com/TOTO-git-q/t650d
   cd t650d
   powershell -ExecutionPolicy Bypass -File install.ps1
   ```

   `install.ps1` adds a Startup-folder shortcut that runs `pythonw t650d.py` (no console window)
   and starts the driver now. `uninstall.ps1` stops it and removes the shortcut.

To run it by hand instead:

```powershell
pythonw t650d.py            # run in the background
python  t650d.py --debug    # console log of every frame
python  t650d.py --stop     # stop the running instance (the pad goes back to native mode)
python  t650d.py --native   # only put the pad back into native firmware mode
```

## Configuration

Defaults live in `DEFAULTS` at the top of `t650d.py`. To override any of them, create
`config.json` next to `t650d.py` (see `config.example.json`) and restart the driver.

This configuration was used for the Windows 11 two-finger trial in REAPER.
Windows handles two-finger pan and pinch. On lift the driver requests an inertia
stop. If the native API is unavailable, subsequent gestures use direct wheel output.

```json
{
  "two_finger_mode": "native",
  "scroll_smooth_s": 0,
  "inertia": false
}
```

For diagnostics, start with `--trace-gestures` to record four two-finger strokes
or `--trace-edges` to record four one-finger passes. The log includes contact
coordinates; edge traces also include the requested pointer movement.

| Key | Default | Meaning |
|---|---|---|
| `pointer_gain_slow` / `pointer_gain_fast` | 7 / 22 | Pixels per mm of finger travel at slow / fast speed |
| `scroll_gain` | 45 | Wheel units (120 = one notch) per mm |
| `two_finger_mode` | `"wheel"` | Experimental `"native"` sends two contacts to a Windows 11 synthetic Precision Touchpad. Windows handles pan, direction and pinch. Wheel gain, axis lock and smoothing apply in wheel mode. With inertia off the driver requests a native inertia stop on lift; application behavior may vary. If the API fails, subsequent gestures use wheel mode. |
| `scroll_accel` | 0 | 0 = strictly linear scrolling |
| `scroll_smooth_s` | 0.010 | Seconds of wheel smoothing. Set to 0 for direct two-finger scrolling. Each moving report emits available wheel units and carries fractional units forward. Inertia continues on timer ticks after lift. |
| `natural_scroll` | null | null = follow the Windows touchpad setting |
| `inertia`, `inertia_tau` | true, 0.38 | Momentum on/off, and its decay time in seconds |
| `pinch_mode` | `"touch"` | `"touch"` = smooth injected pinch, `"wheel"` = Ctrl+wheel |
| `pinch_gain` | 1.0 | Zoom ratio = (finger distance ratio) ^ gain |
| `physical_click` | `"driver"` | Use `"hardware"` only if Logitech's receiver driver is still installed (see Troubleshooting) |
| `swipe4_up` ... `swipe4_right` | null | `{"exe": "app.exe", "launch": "<path or shell:AppsFolder\\AUMID>"}` |

## Troubleshooting

- **Every physical press is a double click.** Logitech's own receiver driver is still installed
  (it comes with SetPoint or the Unifying Software) and forwards the firmware click as well.
  Uninstall it and replug the receiver, or set `"physical_click": "hardware"`.
- **The pad does nothing after a crash.** It is still in raw mode. Run `python t650d.py --native`,
  or switch the pad off and on.
- **No input reaches some windows.** Windows blocks injected input to elevated (admin) windows
  unless the injecting process is elevated too.
- **`mousehook.py` makes the whole mouse laggy while it runs.** That is expected for a Python
  low-level hook. Use it only briefly, for diagnostics.

## Development

```powershell
python test_docs.py                     # check README UTF-8, Chinese section and anchor
python test_engine.py                    # offline gesture-engine regression tests (no device needed)
python t650d.py --debug *> debug.log     # record real frames
python replay.py debug.log               # replay a recording through the engine; lists clicks and flags double clicks
python probe.py                          # list Logitech HID collections, HID++ devices and touchpad info
python rawdump.py 10                     # dump raw 0x6100 reports for 10 s
```

| File | Role |
|---|---|
| `t650d.py` | Entry point, config defaults, `Pad` (raw-mode control, frame assembly, reconnect) |
| `engine.py` | Gesture engine: raw contacts in, pointer / clicks / scroll / gestures out |
| `hidpp.py` | HID++ 2.0 request/response over the receiver, threaded reader |
| `winhid.py` | Minimal Windows HID access (SetupAPI + overlapped I/O) via ctypes |
| `inject.py` | SendInput wrappers (move, buttons, hi-res wheel, key chords) |
| `touch.py` | Two-contact touch injection used for the linear pinch zoom |
| `apps.py` | Bring an app window to the front, minimise it, or launch it (4-finger swipes) |
| `test_docs.py` | Checks README UTF-8 encoding, Chinese section, and Markdown anchor |

AI coding agents: read [AGENTS.md](AGENTS.md) first.

## Project Origins and Attribution

T650D builds upon the original [t650d project by TOTO-git-q](https://github.com/TOTO-git-q/t650d),
an open-source user-mode Windows driver for the Logitech T650 touchpad. The
original project laid the foundation for direct hardware communication, raw
touch processing, high-resolution scrolling, and gesture recognition.

This fork adds an experimental Windows Precision Touchpad mode for two-finger
panning and pinch-to-zoom, improves receiver recovery after unplugging and
reconnecting, and lets users choose the two-finger input mode in
`config.json`. Broader Windows gesture integration and a dedicated settings
window are planned. Installation currently uses PowerShell scripts, and a
packaged Windows installer is an optional future milestone.

We thank TOTO-git-q for sharing the original work and making this project
possible. T650D remains open source under the [MIT License](LICENSE) and
preserves the original copyright and license notices.

## Credits

Details of the HID++ `0x6100` raw-report layout were learned from the Linux kernel driver
`hid-logitech-hidpp` (no code was copied). Gesture behaviour is modelled on libinput, macOS
and Windows Precision Touchpad.

## License

[MIT](LICENSE)

---

## 中文说明

**t650d** 是一款面向 **罗技 T650 无线充电式触控板**（通过 Logitech Unifying 接收器连接）的 Windows 用户态驱动，用于替代罗技 SetPoint。它完全运行在用户态，不需要内核驱动、驱动签名或管理员权限，也不需要通过 `pip` 安装任何第三方依赖。

### 主要功能

- **双指滚动**：线性、高分辨率滚动，并支持惯性。SetPoint 原本按滚轮刻度逐格跳动；t650d 则可输出细小、连续的滚动增量。
- **双指捏合**：以光标位置为中心平滑缩放；缩放比例会根据两指间距的变化作线性响应。
- **轻触操作**：支持轻触、双击，以及轻触后再次触摸并移动来拖动；双指轻触对应右键，三指轻触对应中键。
- **实体按压**：按压时，一指、两指、三指分别对应左键、右键和中键；触控板右下角区域对应右键；按住并移动可拖动。
- **三指手势**：向上滑动打开任务视图（Win+Tab），向下滑动显示桌面（Win+D）；向左或向右滑动切换窗口（Alt+Tab）。保持手指接触并继续滑动，可逐个切换窗口；抬起手指即可选中。
- **四指手势**：向上、向下、向左或向右滑动均可在配置文件中绑定应用程序。手势会将应用窗口切换到前台；如果窗口已经在前台，则将其最小化；如果应用尚未运行，则启动应用。
- **拇指误触抑制**：识别并忽略搁在触控板下沿的拇指，避免误触影响指针移动或手指数判断。
- **自动重新连接**：触控板休眠后唤醒、设备重新连接或 Unifying 接收器拔插后，驱动会自动重新接管设备。
- **滚动方向和轻触设置**：遵循 Windows 精密触控板设置。

### 安装说明

1. **卸载 Logitech SetPoint，或至少先退出它。** 如果 SetPoint 与 t650d 同时运行，二者会争用触控板。
2. **拔下 Unifying 接收器，再重新插入。** 卸载 SetPoint 时，也会一并移除 Logitech 为接收器 HID++ 接口（`MI_02`）安装的驱动。重新插入接收器后，Windows 才能重新绑定系统自带的 HID 驱动。如果没有完成这一步，t650d 的日志可能会显示：`no Logitech HID++ long-report collection found`。
3. **获取代码并设置开机启动：**

   ```powershell
   git clone https://github.com/TOTO-git-q/t650d
   cd t650d
   powershell -ExecutionPolicy Bypass -File install.ps1
   ```

   `install.ps1` 会在 Windows「启动」文件夹中创建快捷方式，让系统登录后通过 `pythonw t650d.py`（不显示控制台窗口）启动驱动，同时也会立即启动驱动。运行 `uninstall.ps1` 可以停止驱动并删除该快捷方式。

如需手动运行，可使用：

```powershell
pythonw t650d.py            # 在后台运行
python  t650d.py --debug    # 在控制台输出每一帧的调试日志
python  t650d.py --stop     # 停止驱动，并将触控板恢复为原生模式
python  t650d.py --native   # 只将触控板恢复为原生固件模式
```

更多配置选项、故障排查和开发说明，请参阅上方英文文档。
<!-- keywords: 罗技 T650 Windows 驱动, T650 Windows 11 触控板, SetPoint 替代方案,
T650 流畅滚动, T650 双指滚动, 罗技无线充电式触控板, Unifying 接收器, HID++ 0x6100 TouchPad Raw XY -->
