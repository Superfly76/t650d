# T650D product specification

Draft for review. This document records the agreed product behavior and the
evidence needed to choose an input path. Implementation is on hold during review.

## Product scope

T650D is a Windows-wide SetPoint replacement for the Logitech T650 with its
Unifying receiver. The Windows 11 target is the behavior of a physical Windows
Precision Touchpad, including responsiveness, dependable gestures, and recovery
when the device or PC changes state. Windows 11 is the release test platform.
Keep Windows 10 compatibility on a best-effort basis through wheel mode until it
can be tested. Other touchpads and receiver types are outside this spec.

## Input and compatibility

- Provide dependable pointer movement, clicks, taps, drag, two-finger pan and
  pinch, and standard three- and four-finger gestures. Where the input path
  supports it, Windows Touchpad Settings owns standard gesture behavior. With
  Windows defaults, test that four-finger left and right swipes switch virtual
  desktops. Keep custom T650D app shortcuts available as explicit overrides.
- Evaluate the fuller Windows 11 synthetic touchpad API in user mode first.
  The current native mode sends two-finger pan and pinch to Windows. Establish
  which remaining gestures, clicks, and pointer behavior Windows can own through
  the fuller path. Test ordinary signed-in use, elevated apps, and sign-in
  separately against a physical Precision Touchpad and report the observed limits.
- Make Windows-handled two-finger input the default for new Windows 11 installs
  after qualification. Keep wheel mode available by choice and as an automatic
  fallback when native input is unavailable. Keep existing installations on
  their chosen settings until the user approves a switch.
- Consider a signed device driver only if tests identify a meaningful gap in
  coverage, latency, or stability. Decide separately whether the gain justifies
  driver development, signing, and ongoing support.
- Track reliably wherever the receiver reports usable contacts. Use the recorded
  glass measurements as the baseline for the tested unit. Investigate a change in
  the observed boundaries using the same physical measurement method.
  [Usable glass measurements](../ROADMAP.md#2-investigate-the-usable-glass-area)

## Settings, install, and upgrades

- Provide a simple, lightweight settings dialog for choices that Windows does
  not expose, including the T650D input mode and T650D-specific options. Users
  can change these choices without editing a configuration file. Use Windows
  Touchpad Settings for standard gestures wherever supported.
- Use the Compact prototype layout for a separate, on-demand WinUI 3 settings
  window with Fluent styling. Show the input mode and relevant controls in one
  window, with wheel-only options available when applicable. The settings
  process exits when the window closes. Keep UI work outside the driver input
  loop and verify packaging and startup cost before release.
- Preserve existing preferences through upgrades. Before a proposed behavior
  change takes effect, explain what will change, including any preference the
  new mode cannot honor. Let the user keep the current setup or try the new mode,
  and let them change that choice later in settings.
- Verify fresh install, startup at sign-in, upgrade, and uninstall. Uninstall
  must return the T650 to basic firmware operation. Verify receiver reconnect
  and the return to basic firmware operation when T650D stops normally.

## Wake recovery

- As soon as the signed-in desktop is usable, the first pointer movement and
  two-finger scroll should feel as they did before sleep. Recovery is automatic,
  without restarting T650D or unplugging the receiver.
- If smooth scrolling is unavailable, preserve basic firmware pointer movement
  and stepped scrolling while T650D retries at a low rate for as long as Windows
  is awake. A cycle that enters fallback misses the first-touch target.
- If T650D can reliably observe the pad's activity, wait for a pause before
  switching out of fallback. Otherwise switch automatically after a short grace
  period. Check for interruption during a long scroll in both cases. A reliable
  indicator of firmware activity and the grace period remain to be established.

## Acceptance checks

| Area | Evidence to collect |
| --- | --- |
| Pointer and gestures | Compare clicks, taps, drag, pointer motion, pan, pinch, and three- and four-finger gestures against a physical Precision Touchpad. Check that Windows gesture-setting changes carry through where supported. Include elevated windows and sign-in in the comparison and record any coverage differences. |
| Responsiveness and stability | Compare the candidate with the current T650D build and a physical Precision Touchpad under the same conditions. Record pointer response, scroll consistency, CPU use, and wake recovery. Choose the input path based on the measured results. |
| Sleep and wake | Pass three consecutive sleep/wake cycles with File Explorer, a browser, and REAPER each getting one first-touch test. Compare each app against its own behavior before sleep. Exercise firmware fallback separately and check the return to smooth scrolling. |
| Compatibility | Verify wheel mode by choice and after simulated native input failure. Confirm that the physical click produces one click and that reconnect and restart recover input. |
| Installation and settings | Verify clean installation, sign-in startup, upgrade with existing preferences, a clear choice before any behavior change, and uninstall with basic firmware operation restored. |

## Release criteria

A user-mode release is eligible when it passes the Windows 11 checks for
everyday signed-in use, including gestures, responsiveness, stability, and wake
recovery. Coverage gaps at sign-in or in elevated apps are acceptable for that
release if the release documentation describes the observed limits. Use those
results to judge whether a signed driver is worth pursuing for broader coverage.

Set measurable performance thresholds from the baseline measurements before
qualifying a candidate or promoting a new default.

See the [glossary](../GLOSSARY.md) for input-mode and recovery terms.
