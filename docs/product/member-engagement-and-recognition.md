# Member engagement and recognition programme

## Purpose and principles

Provide each member with a transparent personal activity score and a fair quarterly and annual recognition programme. This is an engagement measure, not a measure of loyalty, political agreement, work performance, or employment value.

The programme must:
- show each member their own score, point history, rule version, and period;
- use only verified, meaningful participation events;
- publish point rules before a scoring period starts;
- apply the same rules to all eligible members, with accessible alternatives;
- prevent duplicate, automated, or manipulated events;
- allow members to question and appeal an event or score;
- keep voting choices secret and record only participation for points;
- never reduce a member's score for inactivity or disagreement.

## Events that may earn points

The exact values below are a proposed starting schedule and must be approved by the union before activation.

| Verified activity | Proposed points | Limit |
|---|---:|---|
| Participate in an official union poll/vote | 10 | Once per eligible poll; store participation only, never the choice |
| Complete a published information briefing and acknowledge it | 3 | Once per item; acknowledgement is not proof of comprehension |
| Attend an official meeting or training and have attendance confirmed | 8 | Once per event |
| Submit a constructive suggestion through an official channel | 5 | Once per accepted submission |
| Complete a committee-approved survey | 5 | Once per survey |
| Participate in an approved volunteer or union activity | 10 | Once per event, attendance confirmed |
| Log in or open the app | 0 | No points |

A member must not receive points merely for opening a news item, repeatedly refreshing a page, logging in, or clicking through content. Reading acknowledgement should be labelled as acknowledgement, not proof that the member understood the material.

## Scoring and periods

- Keep an append-only activity ledger; do not overwrite historical events.
- Every event has a unique idempotency key, member reference, event type, source, occurred_at, verified_at, rule_version, points, and verification actor or system.
- Enforce one award per member per eligible event and period.
- Calculate the visible score from ledger entries, not from client-submitted totals.
- Show current quarter, year-to-date, and previous completed periods separately.
- Publish quarterly recognition and annual recognition only after a review window.
- Use tie-breakers published in advance, such as broader category participation; if still tied, share the recognition rather than using arbitrary hidden criteria.
- Provide an appeal/correction process and retain an auditable reason for adjustments.

## Privacy and fairness

- A member can view their own detailed activity history and score.
- Other members see only public recognition results approved under the programme rules; no one can browse another member's detailed access history.
- Authorized programme administrators may review records needed for verification and appeals, with audit logging.
- Do not score or expose sensitive categories, political or workplace opinions, medical information, or the member's voting choice.
- Do not publish raw login counts, timestamps, reading behaviour, or detailed activity trails.
- Provide non-digital participation routes where appropriate so members without reliable app access are not disadvantaged.
- Do not use the score for employment decisions, discipline, union rights, eligibility to vote, or access to services.
- Establish retention periods and member notice before collecting activity data.

## Architecture

1. OT Union Hub remains the system of record for membership identity and status.
2. The management portal stores a pseudonymous linked member reference and the verified engagement ledger; it does not create a second membership profile.
3. Events are accepted only from authenticated, approved sources (Hub integration, poll service, meeting attendance workflow, approved forms).
4. The server applies versioned point rules and idempotency checks.
5. The member cabinet displays personal score, event history, and the current rules.
6. A separate recognition view displays quarterly and annual results according to approved visibility settings.

## Governance and launch gates

Before activation, the union must approve:
- point values, caps, eligibility, period boundaries, tie-breakers, and appeal process;
- whether recognition is individual, by circle, or both;
- privacy notice, retention period, access roles, and public display consent;
- accessible offline alternatives and how attendance/participation is verified.

Do not enable public leaderboards or automated awards until the rules and privacy notice are formally approved. Initial implementation should run in a non-public pilot mode with synthetic data.

## Acceptance criteria

- A repeated event cannot award points twice.
- A member cannot submit their own score or forge a verified event.
- A vote event records participation only, never the selected option.
- A member can see only their own detailed history.
- A member can see the point rules and why each award was made.
- Adjustments require a reason and create an audit event.
- Quarterly and annual totals are reproducible from the ledger and rule version.
- Inactivity never subtracts points.
