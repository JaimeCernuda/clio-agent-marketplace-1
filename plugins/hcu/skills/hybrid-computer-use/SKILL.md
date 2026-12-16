---
name: hybrid-computer-use
description: The Hybrid Computer Use driver's own reference, as its authors wrote it, on which channel fits which state, how to batch actions and what each error code asks for. hcu-operator, which does the driving, starts with the working rules in its prompt. Read this when you make an AX or GUI call yourself, or when a call fails with a code you cannot answer from what you have. Whether this driver fits and what the person agreed to are in drive-the-desktop.
---

# Hybrid Computer Use

This skill is the driver's own usage. Whether this driver fits the request at all, and
what the person has to agree to before input is sent, are in `drive-the-desktop` (plugin
`desktop-control`, which comes with this one): read it before the first input of every
task, a later task in the same conversation included, because this driver takes over the
mouse and keyboard and the person may be back at them.

The driving itself belongs to `hcu-operator`, the small fast agent this plugin brings
(`drive-the-desktop` says what to put in its task). What follows is for the one call you
make yourself, and for reading what an operator reports. The operator's prompt holds the
working core of the two files below and what was measured on Windows, so an operator
starts without them.

The Hybrid Computer Use connector gives the agent two tools, `AX` (the accessibility
tree: applications, windows, controls found by role and name) and `GUI` (the screen:
screenshots and input at pixels). Their descriptions give the call shapes. The two files
beside this one are the driver's own guidance, written by its authors and kept here as
they published them:

- `base.md` holds the principles: what to do before acting on a person's data, who owns
  the state of an open document, when to batch, and which evidence proves which kind of
  result. Read it when you drive a task yourself.
- `hybrid.md` says which channel fits which state (the shell, a running browser's own
  endpoint, `AX` or `GUI`), how to read and plan from one observation, how to wait on a
  state, how to read long text on Linux, and what each error code asks the agent to do.
  Read it when you drive a task yourself. Its last section, "When Something Fails",
  is the one to open when a call returns an error you cannot answer.

The order between the two tools is the driver's own, from the table in `hybrid.md`: `AX`
for menus, dialogs and fields, `GUI` for what `AX` lacks. `AX` finds a control by its role
and name, acts on it and reports what changed, in one call and without a picture; that is
what makes this driver fast. `GUI` is for what has no name to address: a canvas, a drawing,
a drag. Its screenshot is the whole desktop, every monitor, so it also costs the most to
read and carries everything else that is on the person's screen into the conversation.
Start from `AX`, and take a screenshot when the tree does not hold what the step needs or
when a result has to be judged by eye; then zoom on the window in question.

## On Windows

Measured with driver 1.0.2 on Windows 11, with Excel:

- **`type` and `keypress` are not the same kind of input.** `type` hands the characters to
  the focused control as messages. An ordinary text field takes them. A surface that reads
  the keyboard itself does not: a spreadsheet's cell grid and the Start menu's search box
  received nothing, from `GUI` and from `AX` alike, while the call still reported the input
  as sent. `keypress` presses real keys and did reach them, so text for such a surface goes
  as key presses, one key per character, in one batch (`2`, `2`, `.`, `5`, `ENTER` filled a
  cell in under two seconds). When typed text does not show up, that is this, not a missed
  frame: sending the same `type` again does not help.
- **A large application's tree can come back incomplete and slowly.** On Excel, a `find`
  answered `coverage: partial` with no match for a cell, and each `AX` call that acted on the
  window took 25 to 50 seconds. A partial answer means the tree does not hold the control,
  so the step is one for the keyboard or the screen.
- **An application is started outside CLIO's sandbox.** A shell command that starts a
  windowed application from inside the sandbox fails with an RPC endpoint error or opens
  nothing, however it is launched. Ask for the outside-sandbox run, with the reason, on the
  first try, and give that command no deadline: it comes back as soon as the command ends,
  naming the program it left running.
- **`activate` is refused while something else holds the foreground**, such as an open
  Start menu. Close that first (`ESCAPE`), then activate.

The driver sends real mouse and keyboard input to the signed-in desktop, so the person
has agreed to keep their hands off it for the task (the `drive-the-desktop` skill of the
`desktop-control` plugin says when and how that is settled). Which driver to use, and how
to install or remove one, are in that plugin too: this skill is only the driver's own
usage.
