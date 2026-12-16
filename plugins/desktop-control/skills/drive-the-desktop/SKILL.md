---
name: drive-the-desktop
title: Drive the desktop
description: Use when a request needs a desktop application on this computer operated, such as opening a program, clicking its menus, filling its dialogs or reading what its windows show. Decides whether the desktop is the right route, who has the desktop while the agent works, and what counts as done. The agent that talks with the person settles these, before it hands the driving to an operator.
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
`install-desktop-driver` skill. Below the driver is `raw-desktop-control`.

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

Two questions come first: what kind of desktop this is, and what is already installed.

- **The desktop.** The result of `offer_plugin` for the driver's connector carries
  `desktop: {kind, reachable}`. The kind is `x11`, `wayland`, `windows`, `macos`, or `none`
  when the computer has no desktop session. `reachable: false` means CLIO's process cannot
  get to the session. A result of `connector_not_available_on_this_computer` shows no card
  and names the kind that ruled the connector out: it means the driver cannot work on
  this desktop, not that the offer was wrong. When the kind is `none` or unreachable say
  plainly that no desktop is available, which also saves the person approving an install
  that could never be used. On Linux the session type is
  cheap to check before installing anything (`loginctl` lists the user's graphical
  sessions with their type).
- **The driver.** `install-desktop-driver` says how to look for it and which version is
  the pinned one. A driver at the pinned version is used as it is: asking the person to
  approve an install of what is already there spends their attention for nothing.

## Opening the application

The operator (below) opens the application through the driver's `launch_app`. That needs
no shell command and no approval of its own.

When you start one from the shell yourself: on Windows a windowed application cannot be
started from inside CLIO's sandbox. The start fails with an error about an RPC endpoint, or
returns with nothing opened, whichever way it is launched. Ask for the outside-sandbox run
with the reason on the first try, and give the command no deadline. The call comes back
once the command itself has ended and names the program that is still running; from then on
that program is a background task of the conversation, and stopping the task closes it.

How the window opens decides whether it takes the person's focus. Measured on Windows
with another window in front: `cua`'s launch by the application's name opened Excel and
Notepad behind it and never came forward; `cua`'s launch by a program path or a file link
and a shell command brought the new window to the front, where it
stayed. So for someone who is working at the machine, the application is opened through
`cua` by name, and any other way of opening it is a foreground step to say beforehand in
the same words as any other. An application the task opened is the task's to close at the
end; one the person already had open is left as it was found.

## The driver

CLIO has one desktop driver, Cua Driver, the `cua` connector. Below it is
`raw-desktop-control`, for a computer where the driver cannot run and for a step its tools
cannot express.

What the driver does behind a person's window was measured on Windows 11 beside a window
that held the focus:

| Step | The person's window |
| --- | --- |
| Opening an application by its name | kept the focus |
| Setting a field's value, clicking a named control in a dialog | kept the focus |
| A whole text edit in Notepad with its Replace and Save As dialogs | kept the focus from start to end in one run; a menu's popup took it in another |
| A click on a cell or a ribbon command inside Excel or Word | lost the focus to that application, which kept it |
| A key combination sent to Excel's main window | refused in the background; it needs the foreground |
| A canvas, a 3D view | needs the foreground |

So there is no question to ask before starting: begin in the background. Ask the person
only when a step needs the foreground, as the next section says. Tasks inside a spreadsheet
or a document are changed as files, by the first section of this skill, and do not come
here at all.

Three tasks that end in a file, with the desktop free, took the operator 27 to 41 seconds
each (a text edit with dialogs, a file's property, a pixel task in a paint program), every
result checked from its file.

The driver's own reference is its plugin's skill, `cua-driver`, for when you make a call
yourself; its operator (below) holds the working rules.

## Giving the desktop to the agent

A step in the foreground sends real mouse and keyboard input to the desktop. Input from
the person at the same time interleaves with it: the agent's click can land in the
person's window and their keystrokes in the agent's. So before the first step that takes
the foreground, the person has agreed to keep their hands off until the agent says it is
done.

- **The task is known to need the foreground when the connector is added** (a canvas, a
  3D view). The offer's `reason` carries the request: what the driver will do on the
  desktop and that the person should leave the mouse and keyboard alone until the agent
  says it is done. Their Add is then the agreement.
- **Otherwise.** Ask with `ask_user` before the first foreground step of the task, since
  an earlier agreement was for an earlier task.
- **`ask_user` answers that nobody is available.** The desktop is the agent's: go on
  without waiting. A run nobody watches was set up by someone who left the machine to it,
  and a question no one can answer must not stall it.

Background work needs no such agreement while it stays in the background:
the application opened by name, controls worked by their names. Tell the operator in its
task whether the person is at the machine, so that it opens the window behind theirs and
hands the focus back if something took it.

## Hand the driving to the operator

The driver's plugin brings an operator, `cua-operator`: a small agent on a fast model
whose prompt holds the driver's batching rules. Once the route and the agreement with the
person are settled, start the operator with the task
(`spawn_agent_task` with `agent`, or `spawn_agents_parallel` with `wait` to get its report
in the same call) and wait for its report. Do not drive the application yourself one
action per step.

The reason is time, and it was measured. A desktop task took 4 to 22 minutes and 35 to 80
model steps when the conversation's own agent drove it, at 1 to 6 dollars: each of its
steps carried the whole conversation and one action. The operator did tasks of the same
size in 27 to 41 seconds and about a dozen batched calls. It starts from the batch, with a
small context, and its pictures and trees never enter this conversation.

The operator knows only the task you write, so the task carries:

- the goal and what counts as done, in the application's own terms ("saved under the
  full path given, and the title bar names the file");
- every value, text and full file path it will need, exactly as they are to be entered;
- what is already open (window titles) and whether to open the application itself;
- who has the desktop: whether the person is working at the machine, and whether a step
  in the foreground is agreed;
- what to leave open and what to close.

One operator at a time: there is one desktop. When its report comes back, check the result
by the evidence the result calls for (a saved file is parsed from disk, which you can do
and it cannot), do not redo its work another way, and tell the person the desktop is
theirs. A report that says a step needs the foreground, or that something could not be
checked, is the operator doing its job: settle that with the person and send it back with
the answer.

Drive a step yourself only when it is one call: a single look at a window, a single read.

## When the person comes back

A target rejected as stale, focus that moved to a window the agent did not open, a
window that moved under the agent, or text in a field that the agent did not type are the
signs of a person using the machine. They are not errors to retry past. Stop
sending input, read the screen again (reading changes nothing), and ask before going on:
input sent into a window the person has moved to would land in their work. The driver's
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
carries the person's mail, messages and other work into the conversation. The driver
captures one window (its window read can include a picture of that window). On Windows, `raw-desktop-control` has a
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
