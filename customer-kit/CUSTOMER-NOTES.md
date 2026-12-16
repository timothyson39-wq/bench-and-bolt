# Our simulated customer agreement

This is fictional customer practice, not a real client interview. One file per
team. Replace Pending only after a real team decision or observed result.

- Team members / shared repository: Working independently. [Project repository](https://github.com/timothyson39-wq/bench-and-bolt).
- Selected scenario file and customer: [Bench & Bolt](scenarios/repair-shop.md), Maya Chen, fictional bike shop owner.
- Current stage / next conversation: Review 3 integrated build checked against the four agreed stories. Product acceptance remains pending.
- Authoritative spec link: [Four agreed stories and planned checks](../SPEC.md).
- Protected finishing week starts: The finishing period has already passed. Keep the agreed scope fixed.

## Discovery and scope

- Customer need / intended user: The shop coordinator needs one queue to review scattered repair inquiries and communicate an accurate status.
- Two scope options compared: Staff intake (A) takes manual entry but lets staff inspect the bike and ask questions in person. Rider intake (B) lets staff review submissions later, but vague descriptions may make diagnosis difficult.
- Selected option and our reason / tradeoff: Student accepted A for walk-ins because staff can assess feasibility in person. No online intake or booking in this version.
- Agreed scope: Staff registration, calendar and queue, repair decisions, and completion with pickup details. See [the specification](../SPEC.md) for fields, transitions, exclusions and planned checks.
- The student chose a generated ID for the bike tag to avoid storing phone numbers. Staff can also search by fictional rider name.
- The rider’s preferred day is optional. Staff enter a required, adjustable estimate after accepting a repair. Neither date guarantees a booking.
- A completed repair requires a diagnosis, work performed and a recorded fee. The student confirmed that $0 is valid. Payment processing is excluded.
- Design/development/QA owners and cross-reviewers: [Solo plan and review gaps](../README.md#responsibilities).

## Change request — Deferred

- First working slice verified for intake and lookup. See [Review 2](../README.md#review-2--first-working-slice) and [checks](../review-2-checks.txt).
- Source: the prepared fictional repair-shop scenario, reviewed after the working slice. No second interview is claimed.
- The optional Needs follow-up marker would add a stored boolean, a pending-only toggle and a read-only indicator after a decision. It would require checks for set, clear, restart, matching views and rejected edits on closed records.
- Deferred because the finishing period had already passed. Keep the original four stories stable for handoff. There is no extra status or automatic message. No flag implementation or separate customer sign-off is claimed.

## Final acceptance: Pending

- Chosen revision / reproducible setup: Pending.
- Happy path, rejected action and restart evidence: [Review 3](../README.md#review-3--integrated-build).
- Simulated customer's acceptance / remaining gaps: Pending.
- Real peer issue, meaningful change and retest: Not yet evidenced; AI is not a peer.
- Solo contribution and AI assistance are documented in the project record.

Keep proposed, agreed, implemented and checked distinct. A recorded agreement
is not a passing test. A passing test is not evidence of a real human review.
