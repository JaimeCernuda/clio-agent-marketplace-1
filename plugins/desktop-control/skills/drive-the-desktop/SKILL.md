---
name: drive-the-desktop
title: Drive the desktop
description: Use when a request needs a desktop application on this computer operated, such as opening a program, clicking its menus, filling its dialogs or reading what its windows show. Decides whether the desktop is the right route, which of the two desktop drivers fits, who has the desktop while the agent works, and what counts as done. The agent that talks with the person settles these, before it hands the driving to an operator.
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

The operator (below) opens the application through the driver: Cua's `launch_app`, or
the Run dialog with Hybrid Computer Use. That needs no shell command and no approval of
its own.

When you start one from the shell yourself: on Windows a windowed application cannot be
started from inside CLIO's sandbox. The start fails with an error about an RPC endpoint, or
returns with nothing opened, whichever way it is launched. Ask for the outside-sandbox run
with the reason on the first try, and give the command no deadline. The call comes back
once the command itself has ended and names the program that is still running; from then on
that program is a background task of the conversation, and stopping the task closes it.

How the window opens decides whether it takes the person's focus. Measured on Windows
with another window in front: `cua`'s launch by the application's name opened Excel and
Notepad behind it and never came forward; `cua`'s launch by a program path or a file link,
the Run dialog, and a shell command all brought the new window to the front, where it
stayed. So for someone who is working at the machine, the application is opened through
`cua` by name, and any other way of opening it is a foreground step to say beforehand in
the same words as any other. An application the task opened is the task's to close at the
end; one the person already had open is left as it was found.

## Choose the driver

`cua` is the first choice for a desktop task. `hcu` is the second driver, for the rows
that name it.

| Situation | Driver | Why |
| --- | --- | --- |
| A desktop task, whoever is at the machine | `cua` | On the same tasks with the same model it was the faster driver on four kinds of six and level on one, it failed almost no calls, and it sets values and types text as characters, so the keyboard layout of the window does not matter |
| The person keeps using the machine while the agent works | `cua` | It opens the application behind their window and works on controls by name without taking the focus: a text edit with its Replace and Save As dialogs in Notepad ran from start to finish behind another window, which kept the focus throughout in one run and lost it to a menu's popup in another. Excel and Word do not allow even that: a click on a cell or on a ribbon command brings their window forward, and they refuse keys in the background. Work inside an Office application takes the person's focus whichever driver does it, so say so before starting, or change the file itself |
| `cua` cannot do the step, cannot be installed or started, or the person asks for the other driver | `hcu` | It sends real mouse and keyboard input, so it reaches whatever a person at the keyboard reaches. It needs the desktop to itself, on an X11, Windows or macOS session |
| Cell formatting, or another long run of keyboard commands in a spreadsheet, on a desktop nobody is using | `hcu` | Excel refuses key combinations in the background, so `cua` works through the ribbon and dialogs and took twice as long there. `hcu` sends dozens of real key presses in one call. Its key names are positions on a US keyboard, so on a window that uses another layout punctuation arrives wrong |
| A Wayland session | `cua` | `hcu` works on X11, Windows and macOS only |
| The operating system refused to start `hcu` (`blocked_by_system_policy`) | `cua` | The refusal is the system's, and CLIO cannot override it. See `install-desktop-driver` |

What was measured (Windows 11, both operators on the same model, the desktop free, six
tasks of the kinds the desktop benchmarks use, one to three runs each, every result checked
from its file; the time is the operator's own, in seconds: the middle run of three, or the
mean of two):

| Task | `cua` | `hcu` |
| --- | --- | --- |
| Replace text in Notepad and save under another name | 33 | 63 |
| A pixel task in Paint | 41 | 102 |
| Sort a table and insert a chart in Excel | 54 | 74 |
| Set a file's property in File Explorer | 27 | 40 |
| Copy cells from Excel into a Word document as a table | 63 | 73 |
| Bold a header and set a currency format in Excel | 96 | 45 |

Both passed every run. Most of `hcu`'s time is the driver's own: it reads a large
application's tree around each batch. Most of `cua`'s is model steps, of which it needs
more when an application refuses its keys.

There is no question to ask before choosing: start with `cua`. Ask the person only when a
step needs the foreground, or before the first input through `hcu`, as the next section
says.

Once a driver is chosen, its operator (below) holds the working rules. The driver's own
reference is its plugin's skill (`cua-driver` for `cua`, `hybrid-computer-use` for `hcu`),
for when you make a call yourself.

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

Background work through `cua` needs no such agreement while it stays in the background:
the application opened by name, controls worked by their names. Tell the operator in its
task whether the person is at the machine, so that it opens the window behind theirs and
hands the focus back if something took it.

## Hand the driving to the operator

Each driver's plugin brings an operator: a small agent on a fast model whose prompt holds
that driver's batching rules, `hcu-operator` and `cua-operator`. Once the route, the
driver and the agreement with the person are settled, start the operator with the task
(`spawn_agent_task` with `agent`, or `spawn_agents_parallel` with `wait` to get its report
in the same call) and wait for its report. Do not drive the application yourself one
action per step.

The reason is time, and it was measured. The same task, twelve values and a formula into a
spreadsheet and a save, took 4 to 22 minutes and 35 to 80 model steps when the
conversation's own agent drove it, at 1 to 6 dollars. Each of its steps carried the whole
conversation and one action. Written as six batched calls it takes about a minute, and
the driver's authors report about seventeen steps and three minutes for a benchmark task.
The operator starts from the batch, with a small context, and its pictures and trees never
enter this conversation.

The operator knows only the task you write, so the task carries:

- the goal and what counts as done, in the application's own terms ("saved under the
  full path given, and the title bar names the file");
- every value, text and full file path it will need, exactly as they are to be entered;
- what is already open (window titles) and whether to open the application itself;
- who has the desktop: for `cua`, whether the person is working at the machine and
  whether a step in the foreground is agreed; for `hcu`, that they agreed to keep their
  hands off the mouse and keyboard;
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
