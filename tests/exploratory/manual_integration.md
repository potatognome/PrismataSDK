# Exploratory and Manual Integration Test Plan

## Terminal Colour Matrix

Run Hello-UDI in representative supported and unsupported terminal environments.
Record the selected colour mode and verify fallback diagnostics are deterministic.

## Interactive Pane Behaviour

Start a live Hello-UDI session and verify:

- menu and input movement remain pane-local after pane switching;
- rendering remains usable after resize;
- output scrolling remains pinned to the latest pane output;
- quit behavior remains capability-backed.
