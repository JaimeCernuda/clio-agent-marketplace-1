---
name: hybrid-computer-use
description: Use before the first AX or GUI call of the Hybrid Computer Use connector, and when one of its calls fails, to read the driver's own guidance on which channel fits which state, how to batch actions and what each error code asks for.
---

# Hybrid Computer Use

The Hybrid Computer Use connector gives the agent two tools, `AX` (the accessibility
tree: applications, windows, controls found by role and name) and `GUI` (the screen:
screenshots and input at pixels). Their descriptions give the call shapes. The two files
beside this one are the driver's own guidance, written by its authors and kept here as
they published them:

- `base.md` holds the principles: what to do before acting on a person's data, who owns
  the state of an open document, when to batch, and which evidence proves which kind of
  result. Read it before the first call of a task.
- `hybrid.md` says which channel fits which state (the shell, a running browser's own
  endpoint, `AX` or `GUI`), how to read and plan from one observation, how to wait on a
  state, how to read long text on Linux, and what each error code asks the agent to do.
  Read it before the first call, and again when a call returns an error.

The driver sends real mouse and keyboard input to the signed-in desktop, so the person
has agreed to keep their hands off it for the task (the `drive-the-desktop` skill of the
`desktop-control` plugin says when and how that is settled). Which driver to use, and how
to install or remove one, are in that plugin too: this skill is only the driver's own
usage.
