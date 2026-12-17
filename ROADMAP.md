# T650 development roadmap

## 1. Studio use and follow-up checks

For ongoing studio testing, keep the latest merged T650D development build
from `main` active with the usual studio input preferences. After merging a
driver change, restart T650D normally to load the updated build and verify that
it reacquires the touchpad. If a test temporarily runs a separate candidate,
return to the latest merged build when the test ends. Record the revision
actually running when collecting baseline or qualification measurements.

On December 2, 2026, the user reported that the T650 worked well over a couple
of days of mixing. This completes the everyday-use trial for native two-finger
input with inertia off. The earlier evaluation project also supported functional
testing in REAPER.

On December 7, 2026, the user reported a day of studio recording, tracking,
and basic mixing. Pinch-to-zoom felt stepped during studio use. The local
configuration selected native two-finger input, and the driver logged a
successful native initialization. The affected view and delivery path for
the observed gesture remain unverified. Formal playback qualification at
the usual audio buffer and underrun measurements remain open.

On December 2, 2026, a same-port Unifying receiver replug passed. The driver
reopened the receiver, found the pad, and restored raw reporting about 11
seconds after reopening. The user confirmed one-finger pointer movement
and two-finger scrolling, and the driver logged that native two-finger
input was ready.

On December 9, 2026, [issue #4](https://github.com/Superfly76/t650d/issues/4)
passed the same-port hardware check on `e427f5fba1b2b9788743d63edf8510b85415b22f`.
The saved candidate `e6d08d2` had exited during the first trial. An offline
regression reproduced the exit when the 30-second health check ran after a
failed reopen. The correction clears connection and frame state before the
reopen attempt.

In the passing retry, the receiver was absent for about 50 seconds. From
Windows detecting the same USB device instance again, T650D reopened the
receiver in 0.42 seconds, restored raw reporting in 11.10 seconds, and
initialized native two-finger input in 11.12 seconds. The driver kept the
same process throughout the replug. The user confirmed pointer movement,
two-finger scrolling, and one click per physical press. Immediately after
reinsertion, the user observed stepped, several-lines-at-a-time scrolling
before smooth scrolling returned automatically. A trace recorded native
contacts after recovery. Normal stop released raw mode
and the original studio launcher resumed with native scrolling and inertia off.

All six offline receiver cases, engine tests, documentation checks, and the
warnings-as-errors import passed. On the same build, 100 Windows named-pipe
cycles returned to 118 process handles after every cycle. The forced write
timed out in 1.007 seconds and the pending read still completed afterward.

A manual Windows S3 sleep/wake test on December 2, 2026 failed automatic
recovery. The driver process survived, but the user reported firmware-style
stepped scrolling after wake. The log showed no automatic recovery, and a
separate HID++ feature query timed out. A clean driver restart reopened the
receiver and restored raw reporting without a USB replug. The driver logged
native two-finger input, and the user confirmed pointer movement and smooth
scrolling. The cause of the missed recovery remains open. Formal audio-buffer
and underrun measurements also remain open.

The first resume-aware build logged the Windows notification and reopened
the receiver within a fraction of a second. Raw reporting appeared about
76 seconds later. The user reported firmware-style scrolling and tried
launching the utility manually. This run did not pass the immediate
recovery check. A follow-up prototype retried discovery at the known T650
slot before falling back to the regular scan. On December 3, 2026, Windows
recorded sleep and resume during the follow-up test, then rebooted after
bug check `0x9F` (`DRIVER_POWER_STATE_FAILURE`, parameter 1 `0x3`). The test
driver log contained no resume entry for that cycle. WinDbg identified the
blocked power request in the NVIDIA display stack. The pending request was
in `nvlddmkm` and Windows' `dxgkrnl` reported a graphics power-request
timeout. The dump identifies the stalled device stack while leaving its
underlying cause open. The crash prevented validation of the T650 resume
changes. The test build was set aside and the accepted studio build restored.
After it reacquired the pad, the driver logged native two-finger input and
the user confirmed smooth scrolling.

In a separate Windows isolation test later on December 3, the utility
was stopped before sleep and the Unifying receiver stayed plugged in.
Windows recorded about 48 seconds between sleep and wake timestamps,
returned to the desktop normally, and kept the same boot session. This
single pass does not establish a cause for the earlier crash or validate
automatic T650 recovery. After the accepted studio utility was restarted,
it reopened the receiver immediately and took about 2 minutes 22 seconds
to find the pad and restore raw reporting. The user confirmed that smooth
scrolling returned without a replug or further intervention.

## 2. Investigate the usable glass area

Use these observations as the tracking baseline for the tested T650. Distances
are from the glass rim to the approximate center of the fingertip.

| Edge | Observed transition | Evidence |
| --- | --- | --- |
| Top | About 20 mm | Marked test. All three strokes tracked at 20 mm, 25 mm, and 30 mm. No touch packets arrived at 10 mm or 15 mm. |
| Left | About 5 mm, with intermittent tracking | Marked bare-glass test. Two of three confirmed strokes at about 5 mm reported motion. All three tracked at 10 mm. |
| Right | About 5 mm | User estimate. The marked test covered the top and left edges. |
| Bottom | About 5 mm | User estimate. The marked test covered the top and left edges. |

Earlier informal checks estimated about 10 mm at the sides and bottom. The
marked left-edge test refined that measurement, and the current right and
bottom estimates remain approximate. The original driver, modified driver and
firmware mouse mode showed similar margins in the informal checks. These
results describe tracking on one unit and leave the underlying sensor and
firmware limits open. Reliable tracking wherever the receiver reports usable
contacts is the product target. Extending the reported area is exploratory.

The unit reported 2832 × 2364 coordinates at about 23.6 units/mm. Two inward
passes started at the top coordinate while contact was still detected. Two
outward passes ended within 0.6 mm of that limit. The extent of the underlying
electrodes and the firmware's sensing limits remain open questions.

A marked-distance test on December 2, 2026 sampled three short, parallel
strokes per distance on the same unit. Distances are from the glass rim to
the approximate center of the fingertip. At the top, 25 and 30 mm tracked on
all three tries. At 20 mm, all three showed sideways motion, with depth
reaching the reported coordinate limit. At 10 and 15 mm, no touch packets
arrived. At the left edge, 10, 15, and 20 mm tracked on all three tries. At
5 mm, the first run yielded one of three, with the mark under painter's
tape. A bare-glass retest at about 5 mm captured motion in two recording
windows, mostly at the left coordinate limit. The user reported likely
missing the first window while lining up their finger. In a repeat with
five-second recording windows, the user confirmed all three attempts. The
receiver sent no packets in the first window and reported motion in the
next two, with a median left coordinate of zero in both. For this unit,
about 20 mm is the top transition and about 5 mm is the left transition,
where strokes can drop out. Tracking on the left was repeatable at 10 mm.
The roughly 5 mm estimates for the right and bottom are user observations
from outside this marked test.

Repeat the marked-distance test if a new input path changes the apparent
boundary, or if a second T650 is available for comparison. Use the same
bare-glass method at the right and bottom edges if those estimates need to be
verified. A new prototype needs evidence that the receiver exposes additional
positions. Verify that motion stops when the finger stops and use the reported
coordinates to drive movement.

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

A temporary receiver capture inspected complete reports before driver filtering.
On three top-edge passes, contact lifted close to the reported coordinate
limit and returned on the inward movement. The capture contained no alternate
contact records exposing additional positions. In firmware mouse mode the
center and top tests showed cursor motion, while the diagnostic receiver
channels exposed no touch coordinates. The firmware side test was interrupted.
This establishes what was exposed in those captures. The sensor's physical
limits and the legacy edge-gesture hypothesis remain open. If new hardware or
documentation warrants another capture, use the following method.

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

For stepped pinch zoom, identify the REAPER view and compare a slow pinch
on the T650 in that view and in a browser. If needed, repeat in the same
REAPER view on a physical Precision Touchpad. Record whether zoom advances
in fixed jumps during the gesture. Compare the app's behavior and reported
contact movement before changing gesture delivery.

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

## 6. Review the GitHub fork relationship

Keep T650D as a GitHub fork of the original t650d project for now. Revisit
whether to remain a fork or become an independently maintained derivative
once the native Windows input architecture, settings window, installer
and independent release plans have matured. This review is optional and
does not block development or releases. Preserve the original Git history,
attribution, copyright and license notices under either choice.
