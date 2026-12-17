# T650D product specification

This specification records the project goals and the evidence needed to qualify
an input path. Track implementation and qualification in the
[T650D GitHub issues](https://github.com/Superfly76/t650d/issues).

## Product scope

T650D gives the Logitech T650 with its Unifying receiver a responsive Windows
Precision Touchpad experience. Prioritize immediate response, standard Windows
gesture parity, and dependable recovery when the device or PC changes state.
The [original t650d](https://github.com/TOTO-git-q/t650d/blob/93880482ea480927fc830802cc8308733afb6208/README.md)
is a starting point. Evaluate its code and features by how well they serve those
goals. Treat its optional four-finger app-launch shortcuts as historical behavior.
Windows 11 is the release test platform.
Keep Windows 10 compatibility on a best-effort basis through wheel mode until it
can be tested. Other touchpads and receiver types are outside this spec.

## Milestones

1. Qualify input and recovery on Windows 11 with the existing script-based
   setup. Prioritize immediate response, low background resource use, dependable
   gestures, and first-touch wake recovery. If a four-finger gesture needs a
   T650D Settings control, the build can qualify for opt-in testing with that
   gap recorded once it passes the other input and recovery checks.
2. Add a lightweight, on-demand T650D Settings window after input and recovery
   are qualified. If it is needed to fill a four-finger gesture gap, qualify that
   control before making the new input mode the default.
3. Consider a packaged installer last. It is an optional milestone.

## Input and compatibility

- Target Windows-handled input for pointer movement, clicks, taps, drag,
  two-finger pan and pinch, and standard three- and four-finger gestures. Use
  Windows Touchpad Settings for the standard behaviors it exposes. Verify that
  four-finger left and right swipes switch virtual desktops with Windows defaults
  and follow a remapping made in Windows Settings. If Windows fails to provide
  desktop switching or remapping for these gestures, supply the missing behavior
  through a T650D gesture configured in the T650D Settings window. A swipe should
  trigger one action.
- Evaluate the fuller Windows 11 synthetic touchpad API in user mode first.
  The current native two-finger mode sends pan and pinch to Windows. Test the
  fuller path in ordinary signed-in use, elevated apps, and at sign-in. Record
  separately whether Windows lists the T650 as a Precision Touchpad device.
- Make Windows-handled input the default for new Windows 11 setups only after
  it qualifies and demonstrates more immediate response than the current T650D
  build. Keep wheel mode available by choice and as an automatic fallback when
  Windows-handled input is unavailable. Keep existing installations on their
  chosen settings until the user approves a switch.
- Consider a signed device driver only if tests identify a meaningful gap in
  coverage, latency, or stability. Decide separately whether the gain justifies
  driver development, signing, and ongoing support.
- Track reliably wherever the receiver reports usable contacts. Use the recorded
  glass measurements as the baseline for the tested unit. Investigate a change in
  the observed boundaries using the same physical measurement method.
  [Usable glass measurements](../ROADMAP.md#2-investigate-the-usable-glass-area)

## Settings window

- Provide a simple, lightweight settings dialog for choices that Windows does
  not expose, including the T650D input mode and any four-finger gesture controls
  needed to fill the tested Windows behavior gaps. Users can change these choices
  without editing a configuration file. Use Windows Touchpad Settings for standard
  gestures wherever supported.
- Use the Compact prototype layout for a separate, on-demand WinUI 3 settings
  window with Fluent styling. Show the input mode and relevant controls in one
  window, with wheel-only options available when applicable. The settings
  process exits when the window closes. Keep UI work outside the driver input
  loop and verify the window's startup cost when qualifying it.
- Preserve existing preferences through upgrades. Before a proposed behavior
  change takes effect, explain what will change, including any preference the
  new mode cannot honor. Let the user keep the current setup or try the new mode,
  and let them change that choice later in settings.

### Optional physical-click suppression

- Test the real T650 before implementing this option. Determine which input
  modes can suppress physical presses from both bottom feet while preserving
  pointer movement, gestures, and taps. Check for clicks forwarded directly by
  the receiver and record what happens during same-port reconnect.
- If the feasibility test passes, add one **Disable physical clicks** switch
  to the Compact Settings window for the verified input modes. Leave the
  switch off by default and preserve existing physical-click preferences.
- With the switch on, physical presses from either foot and physical
  click-and-drag are disabled while T650D controls input. Keep tap-to-click
  and tap-and-drag in Windows Touchpad Settings. The preference persists
  across restarts, and the Settings window indicates unsupported input modes.
- Physical clicks may still come through during firmware fallback. Explain
  this limit in Settings and verify that the selected behavior resumes when
  T650D reacquires input.

[Feature specification](https://github.com/Superfly76/t650d/issues/22) ·
[Feasibility test](https://github.com/Superfly76/t650d/issues/23) ·
[Settings implementation](https://github.com/Superfly76/t650d/issues/24)

## Optional Windows installer

- Include the repository's [MIT License](../LICENSE), with the original
  copyright and permission notices, in every distributable package and installer.
- Provide a single Windows 11 installer for the driver and the Settings window.
  It handles the required runtimes and offers to start T650D at sign-in. A
  fresh install is usable without a separate Python setup or command-line steps.
- If Logitech SetPoint is running, explain how to resolve the conflict before
  starting T650D. Report missing or unavailable prerequisites clearly and leave
  any existing working installation usable if the setup fails.
- Support upgrades from the existing script-based setup and from prior packaged
  releases. Preserve input preferences and the startup choice. Replace the old
  startup entry when adopting an existing installation so one driver instance
  starts at sign-in. Show any proposed input behavior change for approval.
- Provide uninstall through Windows Installed Apps. Stop T650D, return the pad
  to basic firmware operation, and remove installed components and startup
  entries. Preserve user preferences for reinstall. Also verify that stopping
  T650D normally restores firmware operation.
- Select the package format after verifying that it supports the WinUI settings
  process, fresh install, upgrade, and uninstall. Keep Windows 10 compatibility
  on its existing best-effort path until it can be qualified separately.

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

## Input and recovery acceptance checks

Use the current T650D build on the same T650 and receiver as the measured
baseline. Pair timing measurements with hands-on comparisons in the same apps.
Use the studio touchscreen and trackball as references for feel in comparable
tasks. Use a physical Precision Touchpad as an additional reference if one
becomes available.

| Area | Evidence to collect |
| --- | --- |
| Pointer and gestures | Check clicks, taps, drag, pointer motion, pan, pinch, and three- and four-finger gestures. Verify four-finger desktop switching and remapping in Windows Touchpad Settings. If a T650D gesture fills a gap, verify its setting and check that each swipe triggers one action. Include elevated windows and sign-in and record any coverage differences. |
| Responsiveness and stability | Measure time to visible pointer movement and scrolling, scroll consistency, idle and active CPU use, and wake recovery. Look for repeatable improvement in pointer or scroll response without a meaningful regression in the other. |
| Sleep and wake | Pass three consecutive sleep/wake cycles with File Explorer, a browser, and REAPER each getting one first-touch test. Compare each app against its own behavior before sleep. Exercise firmware fallback separately and check the return to smooth scrolling. |
| Scroll inertia | Verify whether REAPER's multitouch swipe inertia preference stops horizontal and vertical scrolling on finger lift. Compare it enabled and disabled in the current T650D build and the candidate with T650D inertia requested on. Use a browser as a reference for behavior outside REAPER. Inertia elsewhere is acceptable if it can be reliably suppressed in REAPER. If the REAPER preference has no effect on the delivered input, assess other ways to suppress it before selecting a default. |
| Compatibility | Verify wheel mode by choice and after simulated native input failure. Confirm that the physical click produces one click and that reconnect and restart recover input. |
| Receiver lifecycle | Rerun the offline receiver and engine checks and the Windows I/O exercise with pending reads and forced write timeouts. On the candidate revision, unplug and replug the Unifying receiver in the same port and verify that the running utility reacquires it, with normal pointer movement and native two-finger scrolling. |
| Studio playback | Measure and record audio underruns at the usual REAPER buffer while exercising the T650, and compare with the current build under the same conditions. Treat previous successful studio use and contact delivery traces as historical evidence. |

Qualify the Settings window in its own milestone. Verify that users can change
modes and applicable controls, keep existing preferences, and close the window
without leaving a settings process running.

If an installer is developed, verify a clean Windows 11 install without
separately installed runtimes, startup at sign-in, script-to-package and
package-to-package upgrades with existing preferences, a clear choice before
any behavior change, and uninstall with basic firmware operation restored.

## Release criteria

A user-mode release is eligible when it passes the Windows 11 checks for
everyday signed-in use, including gestures, responsiveness, stability, and wake
recovery. Document any coverage gaps at sign-in or in elevated apps. Assess gaps
that interfere with daily work, including input failures after restarting the
utility or Windows, before deciding whether a different input path is warranted.

Set measurable performance thresholds from the baseline measurements before
qualifying a candidate or promoting a new default. Promotion requires verified
four-finger desktop switching and remapping. Use Windows Touchpad Settings where
it passes the checks, and qualify any required T650D Settings control for the
remaining behavior before promotion.

See the [glossary](../GLOSSARY.md) for input-mode and recovery terms.
