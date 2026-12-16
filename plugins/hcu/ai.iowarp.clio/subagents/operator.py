"""The Hybrid Computer Use operator: a small, fast agent that carries out one desktop task.

The delegating agent decides that the desktop is the route, settles with the person who
has the desktop, and hands this operator a bounded task. The operator holds the driver's
two tools and nothing else, with the driver's batching rules in its prompt from its first
step, so a task costs a few model steps on a fast model instead of dozens on the
conversation's own.
"""

from clio_agent.sdk import Prefers, PromptFile, Subagent

hcu_operator = Subagent(
    "hcu-operator",
    prompt=PromptFile("prompt/subagents/operator.md"),
    description=(
        "Use for every task that operates a desktop application through Hybrid Computer "
        "Use, once the person has agreed to keep their hands off: it opens the "
        "application, works its windows, dialogs and fields in a few batched calls and "
        "reports what it did with the evidence the application gave. Fast and cheap; it "
        "starts with only the task you write, so give it the goal, the exact values and "
        "file paths, what is already open, and what counts as done. It cannot run shell "
        "commands or read files: check a saved file yourself."
    ),
    tools=["hcu_AX", "hcu_GUI"],
    # The fleet's explore role (Fleet settings) names the fast model; unset, the provider's
    # fast family runs, and with none the delegating agent's model does.
    prefers=Prefers(role="explore", effort="low"),
    max_iters=40,
)
