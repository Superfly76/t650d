# T650 development roadmap

## 1. Qualify the current build for studio use

The current REAPER evaluation installation has a different set of projects,
plug-ins, and settings from the production setup. Use it for functional checks
of fine adjustments, pan, pinch, reversal, and release while switching between
the touchpad and trackball. Browser scrolling, sleep/wake, receiver reconnection,
and clean shutdown can also be checked on this machine.

Production playback qualification is pending access to the normal REAPER
installation. When available, use a familiar project, its usual plug-ins and
settings, and the normal audio buffer size. Compare playback with the touchpad
idle and active, and record any audio underruns or unexpected control movement
before promoting the checkpoint to main.

## 2. Investigate the usable glass area

Aim for real tracking as close to the rim as the sensor permits. Reducing the
top margin to about 10 mm would be a useful improvement. On one T650 the
measured margins to the center of the finger were about 20 mm at the top and
10 mm at the sides and bottom. The original driver, modified driver and
firmware mouse mode produced similar boundaries.

The unit reported 2832 × 2364 coordinates at about 23.6 units/mm. Two inward
passes started at the top coordinate while contact was still detected. Two
outward passes ended within 0.6 mm of that limit. The extent of the underlying
electrodes and the firmware's sensing limits remain open questions.

Compare a second unit if available. Look for published sensor-layout evidence
and documented calibration controls. Proceed to a prototype if positions
beyond the current boundary can be distinguished. Verify that motion stops
when the finger stops. Otherwise document the measured limit.

## 3. Compare native delivery and legacy plug-in controls

Compare the same slow gesture on a Surface Precision Touchpad and the T650,
using the same editor and knob. Keep the generic REAPER UI and a responsive
plug-in as controls. Consider an optional whole-notch compatibility mode only
for confirmed affected editors. Test that no partial motion carries into a
different control.

## 4. Assess a firmware implementation

The goal is for Windows to recognize a **Windows Precision Touchpad** through
the Unifying receiver with t650d stopped. Check what the receiver exposes over
USB first. That determines whether changes on the pad alone could achieve
this goal. A successful trial should show Windows receiving two independent
contacts and handling pan and pinch with the user-mode driver stopped.

Keep the Logitech Unifying receiver as a design constraint. Establish which
component sets the sensor scan area, which contact data crosses the wireless
link, and which USB HID collections the receiver can present to Windows.
Identify documented development tools, supported update and recovery paths,
and spare test hardware. A prototype would need stable contact IDs, contact
lifetimes, accurate physical dimensions, and host-visible touchpad reports.
The current user-mode implementation is the comparison for latency, gesture
behavior, reconnects and recovery.

Microsoft describes the device-facing contract in the
[Windows Precision Touchpad HID collection](https://learn.microsoft.com/en-us/windows-hardware/design/component-guidelines/touchpad-windows-precision-touchpad-collection).
