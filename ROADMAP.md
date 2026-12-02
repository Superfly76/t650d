# T650 development roadmap

## 1. Studio use and follow-up checks

On December 2, 2026, the user reported that the T650 worked well over a couple
of days of mixing. This completes the everyday-use trial for native two-finger
input with inertia off. The earlier evaluation project also supported functional
testing in REAPER.

Formal audio-buffer and underrun measurements, sleep/wake, and receiver
reconnection remain useful follow-up checks.

## 2. Investigate the usable glass area

Aim for real tracking as close to the rim as the sensor permits. Reducing the
top margin to about 10 mm would be a useful intermediate improvement; the
preferred goal is the entire usable glass surface, as close to the rim as real
sensor tracking permits. On one T650 the
measured margins to the center of the finger were about 20 mm at the top and
10 mm at the sides and bottom. The original driver, modified driver and
firmware mouse mode produced similar boundaries. On December 2, 2026, the
user reconfirmed approximately 10 mm at the sides and bottom and 20 mm at
the top. If these are genuine hardware limits, the current behavior is
acceptable; the improvement is exploratory, not a condition of studio use.

The unit reported 2832 × 2364 coordinates at about 23.6 units/mm. Two inward
passes started at the top coordinate while contact was still detected. Two
outward passes ended within 0.6 mm of that limit. The extent of the underlying
electrodes and the firmware's sensing limits remain open questions.

Compare a second unit if available. Look for published sensor-layout evidence
and documented calibration controls. Proceed to a prototype if positions
beyond the current boundary can be distinguished. Verify that motion stops
when the finger stops. Otherwise document the measured limit. Do not extrapolate motion outside
observed coordinates or introduce artificial edge movement.

The configurable bottom 15% resting-thumb rejection region is not a physical
tracking dead zone: it conditionally excludes a stationary contact during
multi-finger use. With the user's wrist rest, this rejection may be unnecessary.
Optionally compare `thumb_zone: 0.0` in local configuration against the current
behavior, checking one-finger edge tracking and two-finger gestures separately.
Do not change defaults without evidence; restore the original setting if needed.

### Investigate legacy Windows 8 edge-gesture regions

On December 2, 2026, after stopping t650d and returning to firmware mouse
mode, the user again observed roughly 10 mm margins at the sides and bottom
and 20 mm at the top. Inward swipes originating at the edges did not move the
cursor. This is a behavioral observation, not proof of absent touch reports.
The T650 originally supported Windows 8 edge gestures (including app switching,
Charms, and app commands); the user suspects these regions may still be
reserved or classified differently in firmware. The bottom-edge purpose and
the correspondence between the historical gesture regions and current margins
remain unconfirmed.

Add an opt-in, bounded diagnostic capture before the filtering in
`Pad._on_report` in `t650d.py`. The current decoder skips records with no
contact ID or nonzero contact type. Inspect the complete packets rather than
assuming that skipped records contain valid coordinates.

- Capture stationary contacts and slow inward/outward strokes at each edge,
  plus center-area controls, with timestamps and raw packet bytes.
- Log reported contact count, ID, type, status, X/Y, pressure-related and area
  fields, and any other report flags; distinguish documented interpretations
  from hypotheses. Include reports outside the normal raw-touch event path
  where observable, and compare native firmware and current raw modes.
- Determine whether the margins produce changing coordinates, clamped
  coordinates, differently classified contacts, edge events only, or no
  observable reports. Correlate with physical finger position and existing
  edge traces. An absent host report does not prove absent sensor detection.
- If genuine additional coordinates are exposed, investigate a reversible
  decoder/configuration change, without weakening palm rejection or accepting
  invalid records blindly. Otherwise investigate documented firmware settings
  and sensor-layout evidence before considering firmware work.

Keep the working driver unchanged during discovery. Do not fabricate
coordinates or infer motion from a mere edge-touch event. Full usable glass
area is desirable, but a confirmed physical limitation is acceptable.

## 3. Compare native delivery and legacy plug-in controls

Compare the same slow gesture on a Surface Precision Touchpad and the T650,
using the same editor and knob. Keep the generic REAPER UI and a responsive
plug-in as controls if a current issue warrants investigation. On December 2,
2026, the user clarified that affected older plug-ins also behaved poorly with
physical modern touchpads and the Surface Dial in scroll mode, and plug-in
updates resolved the issue. Do not design around these obsolete versions or
add a whole-notch compatibility mode absent a new, reproducible need.

## 4. Verify native two-finger rotation delivery

On December 2, 2026, rotating one finger around the other in the Windows
Photos editor produced some zoom, but no image rotation. Pan and pinch work.
This is an inconclusive application-level observation, not evidence that the
T650 has lost angular information or that Photos supports touchpad rotation.

Build a small, standalone diagnostic using the documented Windows Precision
Touchpad input APIs and `PhysicalGestureRecognizer` where available. Explicitly
register for touchpad input and display/log translation (X/Y), scale, rotation
(angle/delta), contact lifecycle, and timestamps. Consult Microsoft's
[Precision Touchpad programming guide](https://learn.microsoft.com/en-us/windows/win32/input-precisiontouchpad/precision-touchpad-guide)
for the supported API and OS requirements.

- Compare the same pan, pinch, and pivot-style rotation on the physical Surface
  Precision Touchpad and the T650 in synthetic native mode, in the same diagnostic.
- Use `--trace-gestures` to compare raw T650 contacts, effective contacts after
  thumb rejection, and native contact IDs; calculate angle from the two raw
  coordinates to isolate any loss before or after Windows injection.
- Start with both fingers near the center, landing together, then repeat with a
  stationary thumb and compare rejection enabled/disabled if needed.
- Verify that a deliberate rotation changes angle independently of scale, and
  record any limitations of the synthetic gesture-only device or application API.
- Keep this a read-only diagnostic of the working input path; do not add a rotary
  mapping, change existing gestures, or modify firmware merely because Photos
  does not rotate. Preserve the successful studio behavior.

The objective is to understand the native gesture capabilities, not to require
rotation as a new feature. If rotation is unavailable through the synthetic
path, document where it is lost before considering further work.

## 5. Assess a firmware implementation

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
