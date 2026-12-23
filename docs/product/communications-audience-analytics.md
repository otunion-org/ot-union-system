# Communications, audience and content analytics dashboard

## Purpose

Provide the union committee with a privacy-preserving overview of how members and audiences use official communication channels, what content is useful, and when communication is most effective. This dashboard is for planning and improving communication; it is not a tool for monitoring individual members.

## Channels in scope

- OT Union Hub app
- evlel.mn website
- Official Facebook Page, where an approved Meta API connection is available
- Official closed Facebook groups, only where Meta's API and group administrator permissions explicitly permit access
- Other approved official channels added later

Do not scrape Facebook pages or groups, collect private messages, reuse administrator sessions, or bypass platform permissions. If a platform does not expose a metric through an approved API, label it unavailable and offer a manual aggregate report upload. Do not imply that all closed-group member demographics or activity times are available.

## Dashboard sections and visualizations

### 1. Audience profile

- Age bands: under 25, 25–34, 35–44, 45–54, 55+; use an unknown/not-provided band.
- Gender: woman, man, self-described/another identity where voluntarily supplied, and not provided. Do not infer gender from names, photos, or behaviour.
- Circle and member-status breakdown, only for authorized union reporting.
- Profession/occupation categories only when voluntarily provided, relevant to a defined union purpose, and approved in the privacy notice. Use broad categories and suppress small groups.
- Do not collect or infer religion, belief, political views, ethnicity, health, or other sensitive traits for audience analytics. In particular, do not create a religion or clergy category.

Display both counts and percentages, the data source, sample size, reporting period, and last refresh time. Unknown values must remain visible rather than being silently excluded.

### 2. Active time and day

- Activity by hour (00:00–23:00), using a heatmap or column chart.
- Activity by weekday (Monday–Sunday).
- Combined weekday × hour heatmap where source volume is sufficient.
- Separate unique active users, sessions, reactions, comments, shares, and page views; never combine unlike measures into one ambiguous “activity” count.
- Display timezone as Asia/Ulaanbaatar and use the event timestamp supplied by the source.
- Show peak hour/day as a descriptive statistic, not a prediction.

### 3. Content performance

For each approved post/article/video:
- title or content reference;
- channel and publication date;
- views/reach/impressions, clearly distinguished;
- unique viewers where source provides it;
- reactions, comments, shares, saves/clicks where available;
- engagement rate with its exact formula and denominator;
- top content by views and top content by engagement rate;
- content category and format;
- trend over selected period.

Do not rank content using incompatible metrics. Show “not available from source” rather than estimating missing reach or viewer demographics.

### 4. Channel comparison

Compare Hub, website, Facebook Page and permitted group aggregates by:
- reporting period;
- unique audience where comparable;
- views/reach;
- reactions/comments/shares;
- click-throughs to evlel.mn or Hub where measurable;
- data completeness and API connection status.

Clearly mark when metrics have different definitions and are not directly comparable.

### 5. Reporting filters

- Date range: day, week, month, quarter, year, custom.
- Channel, circle (authorized users only), content category, format.
- Export aggregate PDF/CSV for committee reporting, subject to role permissions.
- Every chart includes source, date range, last updated, denominator, and a short definition.

## Data model and ingestion

Create a channel integration registry with:
- channel/provider;
- account/page/group identifier;
- authorized connection owner;
- granted scopes and permission review date;
- connection state and last successful sync;
- metric availability map;
- token secret reference (never the token itself).

Store aggregate analytics snapshots and content-level metrics with:
- source/provider;
- external content ID;
- metric name and value;
- measurement period;
- observed_at / fetched_at;
- source definition/version;
- completeness status.

Use the least data necessary. Prefer aggregate statistics. Avoid importing identifiable follower/member lists or raw individual event histories into the management portal. Do not store Facebook passwords, browser cookies, personal access tokens in code, or private messages.

## Privacy and small-group protection

- Demographic analytics must use voluntarily supplied, purpose-limited data from an authorized source.
- Do not infer gender, age, occupation, religion, or any sensitive attribute from profile pictures, names, posts, or behaviour.
- Do not build religion, political-belief, ethnicity, health, or other sensitive-trait segments.
- Suppress or combine small demographic cells (initial proposal: fewer than 10 people) to reduce re-identification risk; the final threshold must be approved by the privacy review.
- Keep identifiable member analytics restricted to formally authorized roles; ordinary dashboard views should be aggregate.
- Do not expose individual reading times, browsing history, or private group activity.
- Publish a privacy notice explaining sources, purposes, retention, and member rights.

## Roles

- Committee chair / formally authorized committee-wide analyst: approved organization-wide aggregates.
- Communications/media team: content performance and channel-level aggregate metrics.
- Circle lead: only their assigned circle's approved aggregates, where source supports a safe minimum group size.
- Member: no access to other members' personal activity; only their own information where a clear member-facing purpose exists.
- Auditor: read-only access to metric provenance, access logs, and approved aggregate reports.

All access and exports must be audited. Server-side authorization is required; hiding a chart in the frontend is not access control.

## Implementation phases

1. Create dashboard UI using synthetic sample data, clearly labelled as demo.
2. Connect evlel.mn analytics through an approved first-party analytics export/API.
3. Connect Facebook Page insights through official Meta permissions and API review.
4. Assess closed-group metrics separately; only enable if official API access and group admin authorization support the exact metric.
5. Validate metric definitions, timezone, deduplication, retention, and privacy controls.
6. Enable production data only after security and privacy review.

## Acceptance criteria

- Charts distinguish age, gender, hourly activity, weekday activity, and content performance.
- Every number has a source, period, definition, and refresh timestamp.
- Unknown demographic values are not guessed.
- No sensitive-trait inference or religion segmentation exists.
- Facebook data is collected only through approved API scopes or authorized aggregate reports.
- Closed-group access is never assumed.
- Small demographic groups are suppressed.
- Circle-level data is server-side scoped.
- Demo data is never presented as actual OT UNION analytics.
