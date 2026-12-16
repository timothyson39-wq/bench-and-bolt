# Bench & Bolt | Walk-in repair desk

The student approved these four stories in the [simulated interview](customer-kit/CUSTOMER-NOTES.md) on December 16, 2026. The checks below describe the target application. The [SQLite experiment](design/results.txt) covers selected storage rules only.

## 1. Register a walk-in

As a coordinator, I can enter a fictional rider name, bike type (city, road or other) and problem description. Model and preferred day are optional. On save, I immediately see a unique ID to copy to the bike tag. The app records the registration time and creation order and adds the inquiry to Pending review.

**Check** Register two bikes under the same name, leaving one model and preferred day blank. Verify distinct IDs and matching queue entries. Reject missing required fields, whitespace-only problems, descriptions over 240 characters, preferred-day text over 40 characters and unsupported bike types. Explain the error and save no record.

## 2. Find work in the calendar, queue and History

As a coordinator, I can see daily registration counts and distinguish registered, preferred and estimated dates by color and label. I can filter by date or status, sort by registration or preferred date, and search by name or ID across the active queue and History.

**Check** Compare calendar counts and filtered lists against saved examples. An omitted preference creates no preferred-day entry. Search both bikes by name and isolate one by ID. Restart the app with the same store and verify IDs, values, order and statuses survive. Pending review and Accepted stay active. Declined and Completed appear in History.

## 3. Decide and estimate

As a coordinator, I can accept or decline a pending inquiry. Acceptance means the shop will take the job. I then enter a required estimate and can revise it while the job is active. Neither a preference nor an estimate guarantees a date.

**Check** Accept a job before entering its estimate, save a revised estimate and verify it in the calendar and detail view. Decline another inquiry without an estimate. Reject direct completion from Pending review, completion without the required estimate, and changes to final statuses. Verify each rejected action leaves the stored record unchanged.

## 4. Complete a repair and hand it back

As a coordinator, I can mark an Accepted repair Completed after recording the diagnosis, work performed and final fee. The app records the completion date. At pickup, I can match the tag to the ID, type and optional model and explain the work and fee from History.

**Check** Try omitting each required field. A blank fee blocks completion. An explicit $0 allows complimentary work. Verify the completion date, original problem, repair details and fee after restart. Confirm the list and detail view show the same status and staff can identify the next step.

## Boundaries

Use fictional data and staff intake only. Exclude online booking, rider accounts, remote tracking, phone numbers, automated messages, quotes, payment processing and inventory. Any publicly reachable coordinator interface requires server-side authorization. Real peer review and technical verification remain separate from this simulated agreement.
