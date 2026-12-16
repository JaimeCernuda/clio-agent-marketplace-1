---
name: drive-the-desktop
title: Drive the desktop
description: Use when a request needs a desktop application on this computer operated, such as opening a program, clicking its menus, filling its dialogs or reading what its windows show. Decides whether the desktop is the right route, which of the two desktop drivers fits, who has the desktop while the agent works, and what counts as done.
keywords:
- desktop
- application
- window
- click
- type
- screen
- gui
---

# Drive the desktop

Operating an application through its windows is slower and more fragile than any other
route, and it happens on the person's own machine, in front of them. The defaults below
are what keeps it fast enough to be worth doing and polite enough to be welcome. Each one
comes with its reason, because a request can call for something else: depart from a
default when the request needs it, and say why in a sentence.

The words for the tools here are `offer_plugin` (adds a connector or plugin through a card
the person answers), `ask_user`, `shell_bash` (with `outside_sandbox` and an
`access_reason` when it must leave the sandbox) and `run_code`. Installing a driver is the
`install-desktop-driver` skill. Below the drivers is `raw-desktop-control`.

## Take the most precise route first

The desktop is the last option. A connector, an API, a command line or the file itself
says exactly what it changes and can be read back to prove it. The desktop only shows what
a window shows. So the desktop is for a step none of those reaches: a menu with no command behind it, a dialog, state the
application keeps only in its window.

Naming an application does not by itself call for its window. "In Excel, put these values
in column A and save it" asks for a workbook, and writing the file and reading it back is
the precise way to make one. Do that, and say in a sentence that the file was written
directly and not through the application's window, so the person can ask for the window
if that is what they meant.

One thing moves the line the other way: an application that has a document open owns it
and writes its own copy on save, overwriting what was changed in the file underneath. For
a document that is open, the application is the precise route. So is it when the person
asks to see the work done in the application, or says the application route is the point.

## Read the machine

Two questions come before any choice: what kind of desktop this is, and what is already
installed.

- **The desktop.** The result of `offer_plugin` for a driver connector carries
  `desktop: {kind, reachable}`. The kind is `x11`, `wayland`, `windows`, `macos`, or `none`
  when the computer has no desktop session. `reachable: false` means CLIO's process cannot
  get to the session. A result of `connector_not_available_on_this_computer` shows no card
  and names the kind that ruled the connector out: it means this driver cannot work on
  this desktop, not that the offer was wrong. Try the other driver, and when the kind is
  `none` or unreachable say plainly that no desktop is available, which also saves the
  person approving an install that could never be used. On Linux the session type is
  cheap to check before installing anything (`loginctl` lists the user's graphical
  sessions with their type).
- **The driver.** `install-desktop-driver` says how to look for one and which version is
  the pinned one. A driver at the pinned version is used as it is: asking the person to
  approve an install of what is already there spends their attention for nothing.

## Opening the application

On Windows a windowed application cannot be started from inside CLIO's sandbox. The start
fails with an error about an RPC endpoint, or returns with nothing opened, whichever way it
is launched. Start it with a shell command that asks to run outside the sandbox and says
why, on the first try; the person approves it. Use the driver's own way of opening an
application instead where it has one (see the driver's guidance).

A window that has just opened takes the foreground, whichever driver or command opened
it: on Windows a launch asked to start minimized still came to the front and stayed there.
So opening the application is itself a step that takes the person's focus, `cua` included.
Say so before doing it when the person is working at the machine, in the same words as any
other foreground step.

The call comes back once the command itself has ended and names the program that is still
running; from then on that program is a background task of the conversation, and stopping
the task closes it. An application the task opened is the task's to close at the end; one
the person already had open is left as it was found.

## Choose the driver

| Situation | Driver | Why |
| --- | --- | --- |
| The person keeps using the machine while the agent works | `cua` | It acts in the background of a shared desktop where the application allows it, and reports when an action needs the foreground, so it can leave the person's focus and pointer alone |
| The person steps away, or nobody is at the desktop (a script run, a virtual machine, a remote desktop session), on an X11, Windows or macOS session | `hcu` | It sends real input to the signed-in desktop and batches known steps, which is fast when nobody else needs the machine |
| A Wayland session | `cua` | `hcu` works on X11, Windows and macOS only |
| The step needs foreground input (a canvas, a 3D view, an application that polls focus) | Either, once the desktop has been given to the agent | Such a step cannot be done in the background; both drivers then act on what is on screen |
| The operating system refused to start `hcu` (`blocked_by_system_policy`) | `cua` | The refusal is the system's, and CLIO cannot override it. See `install-desktop-driver` |

When the person has not said whether they will keep working, ask, with both choices in one
`ask_user` question and what each means for them in a plain sentence ("I can work while you
keep using the computer, or faster if you leave it alone until I say I am done"). Their
answer picks the row. Asking costs one question; guessing wrong either interrupts their
work or leaves them waiting for nothing.

Once a driver is chosen, read the guidance of its own plugin before the first call
(`hybrid-computer-use` for `hcu`, `cua-driver` for `cua`): the tools, their error codes and
their limits are the driver's, and this skill does not repeat them.

## Giving the desktop to the agent

`hcu` sends real mouse and keyboard input to the desktop, and `cua` does the same when it
works in the foreground. Input from the person at the same time interleaves with it: the
agent's click can land in the person's window and their keystrokes in the agent's. So
before the first call that sends input through `hcu`, or foreground input through `cua`,
the person has agreed to keep their hands off for this task.

- **The connector is being added now.** The offer's `reason` carries the request: what the
  driver will do on the desktop and that the person should leave the mouse and keyboard
  alone until the agent says it is done. Their Add is then the agreement.
- **The connector is already there.** Ask with `ask_user` before the first input of the
  task, since an earlier agreement was for an earlier task.
- **`ask_user` answers that nobody is available.** The desktop is the agent's: go on
  without waiting. A run nobody watches was set up by someone who left the machine to it,
  and a question no one can answer must not stall it.

Background work through `cua` needs no such agreement while it stays in the background,
which is what makes it the choice for someone who keeps working.

## When the person comes back

A target rejected as stale, focus that moved to a window the agent did not open, a
window that moved under the agent, or text in a field that the agent did not type are the
signs of a person using the machine. They are not errors to retry past. Stop
sending input, read the screen again (reading changes nothing), and ask before going on:
input sent into a window the person has moved to would land in their work. The drivers'
own target checks are what notice this, which is why a rejection is worth more as a
signal than as an error to work around.

## Handing the desktop back

When the task ends, or stops early, say so in a sentence: the desktop is theirs again.
They have been waiting for exactly that.

## Verify, then claim

A step is done when the driver confirms it or a fresh read shows it: accepted input is not
evidence. Read the evidence of the kind the result calls for (a saved file is parsed from
disk, a value is read back from the application, appearance needs a look at the window).

Take the look at the target window, never the whole desktop. A whole-desktop capture
carries the person's mail, messages and other work into the conversation. `cua` captures
one window (its window read includes a window screenshot); with `hcu`, whose screenshot is
the whole desktop frame, look at the window with a zoom on its bounds, and look at what
the capture shows before it is kept or shown. On Windows, `raw-desktop-control` has a
helper that captures one window only. A capture that shows another window is deleted.

Some surfaces are not in the accessibility tree at all (a canvas, a 3D view, a rendered
chart). Drive what the tree does hold, say that the rest is not readable that way, and
prove the result from a capture of the window.

## What stays with the person

Windows' UAC prompt and other secure-desktop prompts (no program of the user can read or
capture them, by design), passwords, and one-time codes. Tell the person what is waiting
for them ("a Windows prompt is asking for approval on your screen") and wait for them to
say it is done. The same holds for the operating system's permission prompts for a driver
(see `install-desktop-driver`).

## When nobody is there

In a script run the agent cannot install a driver, add a connector or answer its own
questions: the offer comes back `unattended_no_person` with no card. It uses a driver and
connector a person already set up and allowed. When none is, finish what can be done by
other routes and say what a person has to do first: install a driver (in a conversation
with CLIO, which can do it), add the connector, and allow it to run outside the sandbox.
