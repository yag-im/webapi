# Proposal: Baseline webapi repo-local specs

## Why

yag.im keeps shared architecture and cross-service contracts in the OpenSpec store `yag-specs`, which this repository references. This change gives `webapi` its own baseline for behaviour that only `webapi` owns. The requirements move unchanged from the store (store change `move-repo-internal-requirements`), so each one exists in exactly one place.

## What Changes

- Add 2 requirements describing current `webapi`-internal behaviour, including known defects. Those defects cite `X-nn` from the store's `ISSUES.md`.
- No code changes.

## Capabilities

### New Capabilities

- `browser-session`: Describes webapi-internal handling of browser sessions: the active-user check at sign-in and the two identity mechanisms used by its routes.

### Modified Capabilities

None.

## Impact

- Specs only. Store capabilities relevant to `webapi` remain in `yag-specs`; use `openspec list --specs --store yag-specs` to see them.
