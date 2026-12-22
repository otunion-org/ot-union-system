# OT UNION custom domain deployment

Primary domain: `otunion.org`
Repository: `otunion-org/ot-union-system`
Frontend artifact directory: `frontend/`

## Current deployment boundary

The frontend is a static development interface. It contains no real member or finance data and does not yet have production authentication or API connectivity. Publishing this static interface does not publish the FastAPI backend and must not be treated as production readiness.

## GitHub Pages configuration

1. Merge the reviewed frontend changes into the repository's `main` branch only after the project owner approves the PR.
2. In GitHub repository Settings → Pages, select GitHub Actions as the build and deployment source.
3. Set the custom domain to `otunion.org`.
4. Keep the `frontend/CNAME` file containing exactly `otunion.org`.
5. After DNS verification, enable Enforce HTTPS.
6. Confirm the Actions deployment is successful and verify both `https://otunion.org` and `https://www.otunion.org` after the www record is configured.

## DNS records at the domain registrar

For the apex/root domain `otunion.org`, configure the GitHub Pages A records:

- `185.199.108.153`
- `185.199.109.153`
- `185.199.110.153`
- `185.199.111.153`

For IPv6, configure the following AAAA records if the registrar supports them:

- `2606:50c0:8000::153`
- `2606:50c0:8001::153`
- `2606:50c0:8002::153`
- `2606:50c0:8003::153`

For `www.otunion.org`, configure a CNAME record pointing to `otunion.org`.

Remove conflicting old A/AAAA/CNAME records for the same hostnames. Do not change MX or other email-related DNS records.

## Production requirements still outstanding

- Deploy the FastAPI backend to a supported hosting environment with HTTPS.
- Configure a separate backend API hostname and secure secrets on the server; never place API tokens in frontend code.
- Configure OIDC login and MFA, role/tenant authorization, security headers, logging, monitoring and tested backups.
- Obtain Alpha Fox's documented read-only OT Union Hub API contract and credentials through a secure channel before enabling member-data sync.
- Complete security review and acceptance testing before real personal or financial information is used.

## Safety rule

Until all production requirements are met, the public frontend must remain a non-sensitive preview and must not display or collect real member, personnel, complaint, or financial records.
