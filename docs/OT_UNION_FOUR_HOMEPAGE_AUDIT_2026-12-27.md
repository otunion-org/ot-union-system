# OT UNION four-homepage audit — 2026-12-27

## Executive finding

The four previously discussed HTML entry points are present on `main`, but they are not four independent homepage implementations.

There are only two unique page contents:
1. The public OT UNION homepage, which also hosts the management workspace in the `#workspace` section.
2. A small legacy `management.html` compatibility page that immediately redirects to the unified homepage's `#workspace` route.

The `frontend/` and `web/` trees are byte-for-byte mirrors, so each unique page appears twice for separate deployment pipelines.

## Exact four files

| File | Git blob SHA | Actual role | Decision |
|---|---|---|---|
| `frontend/index.html` | `7e01cef59e232bc29fb89b6acfbdfea40cd636e0` | Canonical deployable frontend homepage; public site and management workspace entry | Keep as the active Render static-site source |
| `web/index.html` | `7e01cef59e232bc29fb89b6acfbdfea40cd636e0` | Exact byte-identical mirror of frontend homepage | Keep only while GitHub Pages workflow still publishes `web/`; do not edit independently |
| `frontend/management.html` | `47ce7347ddd8829db5e89e6c6c42836a0f8a4f9b` | Compatibility redirect to `./#workspace` | Keep as a safe legacy route; it is not a second portal |
| `web/management.html` | `47ce7347ddd8829db5e89e6c6c42836a0f8a4f9b` | Exact mirror of the same compatibility redirect | Keep while `web/` is published; not a separate portal |

## Evidence

- `frontend/index.html` and `web/index.html` have the same Git blob SHA, proving identical file content in the inspected `main` tree.
- `frontend/management.html` and `web/management.html` have the same Git blob SHA, proving identical redirect content.
- Both management compatibility files redirect to the unified homepage workspace route (`#workspace`).
- The main homepage itself contains the public navigation, the management workspace entry point, and the collective-agreement workspace entry point.
- `.github/workflows/check-web-mirror.yml` runs `diff -qr web frontend`, enforcing parity between the two deployable trees.
- `.github/workflows/deploy-website.yml` publishes the `web/` directory to GitHub Pages on pushes to `main`.
- Render's existing `ot-union-frontend` static service uses the `frontend` directory (verified in the separate Render service inventory).

## What this means

The earlier phrase "four homepages" was an understandable description of four entry files / deployment copies, but technically the current `main` branch contains:
- one unique public homepage with an integrated management workspace;
- one legacy management redirect;
- two deployment copies of those same files (`web/` and `frontend/`).

This is not evidence that four independent systems are currently live. A repository tree alone cannot establish which external URLs are currently publicly reachable; domain routing and each hosting provider's deployment state must be checked separately.

## Safe next step — not performed in this documentation PR

The long-term source-of-truth decision should be one canonical frontend source with deployment artifacts generated from it, rather than independently edited copies. Before changing the Pages workflow or removing either directory:
1. Verify which custom domain / URL currently serves GitHub Pages and which serves the Render static site.
2. Confirm `www.otunion.org` resolves to the intended primary deployment.
3. Update deployment automation so both required hosting targets build from the same canonical source (or retire an obsolete target only after domain verification).
4. Keep `management.html` redirect compatibility until old links are no longer needed.
5. Run mirror, link, route, and deployment checks.

## Safety statement

This PR is documentation-only. It does not delete or modify any homepage, redirect, deployment workflow, Render service, GitHub Pages setting, custom domain, DNS record, backend, or database.
