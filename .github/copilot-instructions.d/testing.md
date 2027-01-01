# SDK Testing Instructions

Prioritize tests that falsify structural contracts before adding visual coverage.

Required areas:

- CMF loading and validation
- Schema and manifest loading
- Registry discovery
- Capability resolution
- Framework composition
- Pane location resolution
- Menu routing
- Target pane injection
- Negative and invalid loader paths
- Hello_UDI end-to-end behavior

Test classification:

- Place positive contract and behavior checks under `tests/conformance/`.
- Place rejection, malformed-input, and invalid-path checks under `tests/non-conformance/`.
- Place manual, live-terminal, and environment-dependent investigation procedures under `tests/exploratory/`.
- Adjust file-relative paths when moving tests so fixtures resolve from the PrismataSDK repository root.

Use the smallest deterministic test for a behavior. Update examples when they no
longer demonstrate the supported runtime path.
