# Repair desk design

[Project record](../README.md) · [Stories and acceptance criteria](../SPEC.md) · [Proposed SQLite schema](schema.sql)

## Desk sketch

**Active queue** · Calendar · History  **+ Register walk-in**

Search all records by rider or tag | Status ▾ | Date type ▾ | Sort ▾

| Tag | Rider and bike | Registered | Preferred | Estimate | Status | Next action |
| --- | --- | --- | --- | --- | --- | --- |
| BB-0042 | Rider A · City | Dec 16 | Fri, Dec 18 | Missing | Accepted | Enter estimate |
| BB-0043 | Rider A · Road | Dec 16 | — | — | Pending review | Accept or decline |

*Illustrative data.* A preference is a request. An estimate can change. Neither reserves a time.

**Calendar** · December 16 has two registrations. December 18 has one preference and zero estimates. Use a blue Registered label, amber Preferred label and green Estimated label with separate counts. Selecting a count filters the matching records. A job can appear in multiple date categories. Avoid adding those counts together as a total of unique bikes.

**Pickup** · Open History, match the tag to type and optional model, then read the original problem, diagnosis, work, fee and completion date. A declined record shows the decision with no repair charge entered. List, confirmation and detail all read the same row.

## System boundary

```mermaid
flowchart LR
  A[Staff browser] -->|GET or form POST| B[Flask routes]
  B --> C[Validate input and apply workflow rules]
  C --> D[(Local SQLite file)]
  D --> E[Queue, calendar and detail queries]
  E --> F[Jinja templates]
  F --> A
```

Proposed stack for one trusted desk computer: Python, Flask, Jinja, SQLite and pytest. One local file keeps setup small and lets the app recover after restart. GitHub hosts the documentation only. Bind the app to loopback. Public coordinator access would require server-side sign-in and permission checks. Use fictional rider labels and exclude contact details, payment credentials and the database file from source control.

### One inquiry per row

| Data | Storage and use |
| --- | --- |
| Identity | An increasing integer supplies creation order. Display 42 as BB-0042. Search by exact tag or partial rider label. |
| Intake | Rider, bike type, optional model, problem and optional preferred day. Trim whitespace in Python. Blank optional fields become NULL. |
| Time | Store automatic timestamps in UTC. Group them by shop-local day, proposed America/New_York. Use YYYY-MM-DD for calendar dates. Keep an unspecified preference empty. |
| Decision | Status and editable estimate day. Derive “Estimate required” from Accepted with a missing estimate. |
| Handoff | Diagnosis, work done, integer fee in cents and automatic completion time. Parse currency with decimal arithmetic. Zero is valid. NULL means missing. |

History filters the same table by final status. This avoids copying a repair between tables and keeps its ID stable. It gives a final record, without an audit log of every estimate revision.

### Allowed actions

| Current status | Staff action | Result |
| --- | --- | --- |
| Pending review | Accept or decline | Accepted awaits an estimate. Declined moves to History. |
| Accepted | Set or revise estimate | Remains Accepted |
| Accepted with estimate | Supply diagnosis, work and fee | Completed moves to History |
| Completed or Declined | Read only | Reject any status change |

For each POST, validate the allowed fields, read the saved state and use a parameterized update guarded by the expected status in one transaction. If the state changed, reload and explain the conflict. Redirect after success to the saved record. Reject a failed write before showing confirmation.

**Pattern to compare in Review 2** — Try inline route checks against one shared transition function. Run the same allowed and rejected actions through both. Keep a shared function if it removes repeated decisions across the action handlers without obscuring field errors. Database constraints provide a second check. The comparison has not run yet.

## Story to check

| Story | Planned interface and operation | Observable result |
| --- | --- | --- |
| 1 · Register | POST /inquiries then read the assigned ID | Valid entry appears once. Blank problem leaves row count unchanged. |
| 2 · Find | GET /queue, /calendar and /history | Tag finds the same record after restart. A blank preference adds no date count. |
| 3 · Decide | POST /inquiries/42/decision or /estimate | A direct attempt to complete a pending record fails without a write. |
| 4 · Hand off | POST /inquiries/42/complete then GET /inquiries/42 | Missing fee keeps the repair active. Zero saves and appears in History. |

**Keyboard and phone plan** — Tab from registration through save and search. Check visible focus, labelled errors and focus on the first invalid input. Use Chrome DevTools at 390 px and a phone when available. Replace table rows with stacked details and offer the calendar as a date list. Verify that tag, next action and errors remain readable without color or horizontal scrolling.

**Measure** — Time a classmate locating BB-0042 and identifying the next action without help. Use a stopwatch and record correctness, elapsed seconds and hesitation in the issue. Repeat the same task after a change. No timing data exists yet.

## Reproduce the design check

From the repository root with Python 3 and SQLite 3.37 or newer, run the following with assertions enabled.

```sh
python design/check.py
```

[Probe](check.py) · [Captured output](results.txt)

The probe creates a temporary database, tries invalid writes and checks that every rejected write preserves the prior rows. It revises an estimate, completes a free repair and reopens the file. All four records matched. This checks selected storage constraints only. Calendar behavior, date parsing, form validation, accessibility, server actions and a full app restart still need testing.
