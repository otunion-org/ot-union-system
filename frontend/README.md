# OT UNION — Mobile-first web interface

This folder contains the first responsive management-portal UI shell.

## Preview
Open `index.html` in a browser or serve this folder with any static web server.

## Current scope
- Responsive navigation for mobile and desktop
- Deep navy + gold OT UNION visual direction
- Module landing states for members, circles, finance, documents, collective agreement, grievances, safety and reporting
- No real member or financial data is included
- No authentication or API calls are implemented in this UI preview

## Next integration steps
1. Add OIDC login and MFA before exposing protected information.
2. Connect the members and circles views to the FastAPI endpoints.
3. Add server-side role and tenant authorization checks.
4. Add production hosting, HTTPS, security headers, monitoring and backup/restore tests.

Do not use this static preview to collect or display real member information.
## Custom domain

The production custom domain is `otunion.org`; `CNAME` is included in this frontend folder for GitHub Pages once the reviewed changes are merged and Pages is configured. DNS and HTTPS verification are documented in [`docs/custom-domain-deployment.md`](../docs/custom-domain-deployment.md). This does not make the backend or authenticated management features production-ready.
