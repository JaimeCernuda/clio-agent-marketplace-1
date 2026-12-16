---
name: raw-desktop-control
title: Raw desktop control
description: Use when a desktop step needs more than a driver's tools can express (a loop, a wait on a condition, a retry), or when no desktop driver can be installed or started on this computer. Covers the drivers' command line and Python SDK from code, and the operating system's own accessibility tools (UI Automation on Windows, AT-SPI on Linux, the Accessibility API on macOS) with a worked example that reads a window's controls and presses one.
keywords:
- accessibility
- uia
- at-spi
- script
- desktop
- command line
- sdk
---

# Raw desktop control

The drivers' tools are the default way to act on a desktop, and they stay the default. A
tool call is one step with a check built in. Two things sit below them for the steps a
tool call cannot express, so the agent is never stuck behind what a tool exposes.

- **Level 1, the driver from code.** The driver's command line and, for Hybrid Computer
  Use, its Python SDK. Use them from `shell_bash` or `run_code` for loops, waits and
  conditions: "repeat until the status reads Ready" is one script, where it would be
  dozens of tool calls each carrying a screenshot's worth of context. The driver's own
  target checks still apply, so a script that reaches for something stale is stopped the
  same way a tool call is.
- **Level 2, the operating system's accessibility API.** The same tree the drivers read,
  reached directly: UI Automation on Windows, AT-SPI on Linux, the Accessibility API on
  macOS.

**The rule.** Level 2 is for a machine where no driver can be installed or started, and
for a step neither a driver's tools nor its command line can express. The `access_reason`
of the command says which: "no driver can run here (the system refuses its binary)" or
"the driver's command line cannot express this wait". A driver is better when one is
there, because it adds checks (stale targets, input confirmation) that a hand-written
script must supply itself.

The desktop-sharing agreement of `drive-the-desktop` applies at both levels: wherever a
script sends real input to the desktop, the person has agreed to keep their hands off it.

**The method holds at both levels.**

- Read the window as text before acting, and act on a control found by its name and role,
  never by a remembered position.
- Wait on a state ("the button is enabled", "the title contains Saved") rather than on a
  time. A fixed sleep is either too short and acts on a window that has not changed, or
  too long and wastes the person's time.
- After a page, dialog or window changes, find the control again. A click position from
  before the change may now be a different button: the same spot reads Next on one
  installer page and Finish on the next.
- Capture one window, never the whole desktop, and look at every capture.

## Level 1: Hybrid Computer Use from code

`computer-use` is the driver's executable (its path is what the connector's `driver`
value holds). From a shell:

- `computer-use call AX --args '{"mode":"apps"}'` runs one tool call in its own process
  and prints what the tool returns to a model. `call GUI --args '{"actions":[{"type":"screenshot"}]}'`
  does the same for the screen. Refs do not survive between `call` processes, and a lone
  `call` zoom has no frame to read (send the screenshot and the zoom together with
  `--calls`).
- The daemon keeps refs across commands, and its shorthand commands (`apps`, `observe`,
  `find`, `click`, `type`, `key`, `set`, `select`, `scroll`, `activate`, `close`, `wait`,
  `act`, `gui`, `batch`) take the same arguments as the tools. `--wait` adds a wait step
  after an action, `--json` prints the record, and the exit status says which error code
  it was. `computer-use help cli` has the full usage; `computer-use daemon start|stop|status`
  controls the daemon.

While a daemon is serving the desktop, the connector's own `computer-use mcp` refuses
input (and names `--attach`), though it still reads. So stop the daemon when the script
is done: `computer-use daemon stop`.

The Python SDK is `sdk/python` in the driver's release archive, so under the install
folder. It uses only the standard library (Python 3.8 or later). Set `PYTHONPATH` to that
folder and `HCU_BIN` to the driver's path, then `import hcu_sdk as hcu`. A short loop (the
SDK's own `examples/` show more of the same shapes):

```python
import sys
import hcu_sdk as hcu

d = hcu.connect()
window = next(w for w in d.apps().windows if "Import" in w.title)
for attempt in range(30):
    # A ref that went stale is never retried blindly: find runs again.
    field = d.find(window.ref, role="text", limit=1).matches[0]
    d.set_value(field.ref, sys.argv[1])
    try:
        d.wait({"text": "Ready", "timeout_ms": 1500}, window_ref=window.ref)
        print(f"ready after {attempt + 1} tries")
        break
    except hcu.WaitTimeout:
        continue
else:
    raise SystemExit("the status never read Ready")
```

Errors are classes named after the driver's error codes (`hcu.StaleRef`,
`hcu.WaitTimeout`). After an error that says input may have been sent, read the state
before sending more, exactly as with a tool call.

## Level 1: Cua Driver from code

`cua-driver <tool> '<json>'` calls a tool once (`cua-driver list-tools` lists them,
`cua-driver describe <tool>` shows one's arguments). A run of several calls passes the same
non-default `session` label on every call that accepts one, since an unnamed call's session
ends with the call and its element tokens go with it:

```sh
cua-driver start_session '{"session":"run-1"}'
cua-driver get_window_state '{"session":"run-1", ...}'
cua-driver end_session '{"session":"run-1"}'
```

For a loop, a branch or a retry, the driver has `run_script`: a script of JavaScript over
its own `cua` API, run in one call with time and call limits. The driver's `WORKFLOW.md`
(section Script a flow) says how it is written. Foreground input needs the person's
agreement, as everywhere.

## Level 2: Windows

Reading works from inside CLIO's sandbox; acting does not. A script that finds a window and
lists its controls runs sandboxed. A click with real input and a UI Automation `Invoke` on
another program's control both return without error and without effect from inside the
sandbox, so a script that acts is run outside it (`outside_sandbox`, with the reason), on
the first try.

`references/uia-helper.ps1` is a helper that uses only what ships with Windows: .NET UI
Automation and `user32`. It reads windows as text, finds a control by name, clicks with
real input, waits on state, places windows and captures one window. Copy it out of this
skill's folder into a scratch folder, and dot-source it by its full path at the top of each
PowerShell call (`. 'C:\...\uia-helper.ps1'`). Run a script with
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File <script>`. The functions are
`Find-Window`, `Find-Child`, `Get-Texts`, `Click-At`, `Click-Element`, `Focus-Window`,
`Get-Monitors`, `Set-WindowBounds` and `Save-Shot`; each says what it does in a comment
above it.

`references/windows-traps.md` has the SmartScreen snippet and the traps: the ones that
cost an hour each (every control reading as `Pane`, clicks that miss on a scaled monitor,
a window that will not come to the front). Read it before the first script.

A step that reads a dialog and presses its button:

```powershell
. 'C:\scratch\uia-helper.ps1'
$win = Find-Window '*Setup*' 15                       # wildcards: titles can carry a trailing space
Get-Texts $win                                        # one line per named control: [ControlType|ClassName] Name
Click-Element (Find-Child $win 'Next*' ([Windows.Automation.ControlType]::Button))
```

`Find-Window` and `Find-Child` poll until the thing appears, so they are also the wait.
`Click-Element` sends real mouse input, so the desktop is the agent's while it runs. The
UAC prompt cannot be read or captured at all (it is on the secure desktop): leave it to the
person and say so.

## Level 2: Linux

AT-SPI is the session's accessibility bus, which `gi.repository.Atspi` reads. It needs
Python 3 with `python3-gi` and `gir1.2-atspi-2.0`, a running AT-SPI registry on the
desktop session, and the desktop user's own session bus: if `DBUS_SESSION_BUS_ADDRESS` is
unset, the session's bus is normally at `/run/user/<uid>/bus`. An application started
before accessibility was switched on can be missing from the tree until it is restarted.
This reads a window's controls and presses a button:

```python
import gi

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi


def walk(node, depth=0):
    yield node, depth
    for i in range(node.get_child_count()):
        child = node.get_child_at_index(i)
        if child is not None:
            yield from walk(child, depth + 1)


def find_window(part):
    desktop = Atspi.get_desktop(0)
    for i in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(i)
        if app is None:
            continue
        for j in range(app.get_child_count()):
            window = app.get_child_at_index(j)
            if window is not None and part.lower() in (window.get_name() or "").lower():
                return window
    return None


window = find_window("Preferences")
for node, depth in walk(window):
    print("  " * depth + f"[{node.get_role_name()}] {node.get_name()}")

for node, _ in walk(window):
    if node.get_role_name() == "push button" and node.get_name() == "Apply":
        action = node.get_action_iface()
        for i in range(action.get_n_actions() if action else 0):
            if action.get_action_name(i) in ("click", "press", "activate"):
                action.do_action(i)
                break
        break
```

Run it with `python3` from `shell_bash`. Poll for a state the same way a tool would wait:
read the node's `get_state_set()` and compare with `Atspi.StateType`.

Treat the example as a starting point: read the first print-out before acting on any name
in it, since roles and names differ between toolkits.

## Level 2: macOS

The Accessibility API reads every application's windows through `AXUIElement`. The process
that runs the script needs Accessibility permission (System Settings, Privacy & Security,
Accessibility), which is the person's to grant, and `swift` (the Command Line Tools) to run
it as a script. This reads the first window's controls of a named application and presses
the button with a given title:

```swift
import AppKit
import ApplicationServices

func attribute(_ element: AXUIElement, _ name: String) -> CFTypeRef? {
    var value: CFTypeRef?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}

func walk(_ element: AXUIElement, _ depth: Int, _ visit: (AXUIElement, Int) -> Void) {
    visit(element, depth)
    let children = attribute(element, kAXChildrenAttribute) as? [AXUIElement] ?? []
    for child in children { walk(child, depth + 1, visit) }
}

guard AXIsProcessTrusted() else { print("no Accessibility permission for this process"); exit(2) }
let args = CommandLine.arguments
guard args.count >= 3,
      let app = NSWorkspace.shared.runningApplications.first(where: { $0.localizedName == args[1] }),
      let windows = attribute(AXUIElementCreateApplication(app.processIdentifier), kAXWindowsAttribute) as? [AXUIElement],
      let window = windows.first
else { print("usage: swift ax.swift <application name> <button title>"); exit(1) }

var pressed = false
walk(window, 0) { element, depth in
    let role = attribute(element, kAXRoleAttribute) as? String ?? "?"
    let title = attribute(element, kAXTitleAttribute) as? String ?? ""
    print(String(repeating: "  ", count: depth) + "[\(role)] \(title)")
    if !pressed && role == kAXButtonRole && title == args[2] {
        pressed = AXUIElementPerformAction(element, kAXPressAction as CFString) == .success
    }
}
print(pressed ? "pressed" : "not pressed")
```

Run it as `swift ax.swift "<application name>" "<button title>"`. The same read in one line,
through System Events' UI scripting, is
`osascript -e 'tell application "System Events" to tell process "<application name>" to get entire contents of window 1'`.
For a capture of one window, `screencapture -l <window id>` takes that window and nothing
else.

Treat the example as a starting point: read the first print-out before pressing anything,
since titles and roles differ between applications.
