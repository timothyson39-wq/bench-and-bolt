# Bench & Bolt
**IS218 · Section 001 · Group Customer Studio**

## Review 4 — Improve and Hand Off

[Download tested code](https://github.com/timothyson39-wq/bench-and-bolt/archive/885696441e902ea8223dd2f8ba45a5c183cffa16.zip) · [Setup and pickup task](HANDOFF.md) · [Code change](https://github.com/timothyson39-wq/bench-and-bolt/commit/885696441e902ea8223dd2f8ba45a5c183cffa16) · [Simulated acceptance](customer-kit/CUSTOMER-NOTES.md)

**Changed** — When a rider comes back, the employee needs to show one repair. On the Review 3 build, opening the first tag receipt with two pending bikes displayed both riders. The new receipt fetches one saved inquiry, has no edit forms and hides desk controls when printing.

**Checked** — Codex reproduced the problem on the earlier revision and ran the same two-rider check on the new build. The [regression test](test_workflow.py) found only the selected rider on the receipt. [21 tests passed](review-4-tests.txt). The [Chrome check](review-4-browser.txt) also reopened a completed repair after restart, confirmed the other rider was absent and generated a PDF. These checks used an extracted copy, a fresh Python environment and temporary databases.

**Next** — Demonstrate BB-0003 from intake through pickup. The print layout still needs a physical printer check. The optional follow-up marker remains deferred.

**My contribution** — I chose a physical tag linked to a unique ID instead of collecting phone numbers. I specified the pickup information, including the work performed and the fee even when it is zero. Codex identified the receipt problem, implemented the fix and ran the checks. I worked independently. There was no classmate issue, peer retry or teammate review.

![BB-0003 pickup receipt with the selected bike and zero fee](review-4-receipt.png)

## Review 3 — Integrated Build

[Run locally](#run-locally) · [Download source](https://github.com/timothyson39-wq/bench-and-bolt/archive/refs/heads/main.zip) · [Workflow rules](workflow.py) · [Simulated customer decision](customer-kit/CUSTOMER-NOTES.md)

**Changed** — I wanted staff to inspect a walk-in before committing to a repair. The desk now lets staff accept first, then enter and revise an estimate. A missing estimate stays visible. The calendar separates the rider’s preferred day from the shop’s estimate. Staff can locate the finished bike by its tag and explain the work and fee at pickup.

**Checked** — [20 pytest cases](review-3-tests.txt) and a [Chrome run](review-3-browser.txt) passed with synthetic records. No peer or teammate review took place.

**Next** — Repeat the handoff from a fresh copy, document remaining limits and prepare the final demonstration.

### Follow BB-0003 through the shop

| Step | Expected and observed in Chrome |
| --- | --- |
| [Register](review-3-queue.png) | A blank problem kept the count at two. Correcting it created BB-0003, a city bike with wheel noise. Refresh preserved three entries. |
| Locate | After restarting Flask, a tag search returned one row. Enter expanded its original description. |
| Decide | Accepting prompted for an estimate. Staff set December 20, then revised it to December 22. The rider had requested December 21. |
| [Calendar](review-3-calendar.png) | Selecting the December 22 estimate counted one bike and opened BB-0003. Each category uses its own date and label. |
| [Pick up](review-3-history.png) | Staff recorded a loose fitting, an adjustment and a $0 fee. A separate bike was declined. After another restart History held both closed records and the desk held one pending bike. |

![Completed repair with pickup details in History](review-3-history.png)

### What could fail

A stale tab can offer an action after another employee has closed the job. Flask locks the write transaction, rereads the saved row and checks the same action policy used to display the buttons. SQLite also enforces transitions. The [direct request tests](test_workflow.py) tried to complete a pending job with valid completion fields, then compared every stored value before and after the rejection. The server returned 422 and the row stayed unchanged. Tests also covered missing estimates, invalid fees, final states and a paid repair of $45.09.

The inline predicate and the shared policy agreed across 32 combinations of state, estimate presence and action. Sharing one function keeps the buttons and server consistent. The [browser check](browser_check.py) also checked horizontal overflow at five widths from 320 to 1280 pixels. These are emulated widths on a desktop.

### Scope and authorship

I chose separate History, calendar counts, editable estimates after acceptance and mandatory completion details with a zero-fee option. Codex wrote and tested the implementation. The kit’s optional follow-up flag was deferred under the finishing-period rule. The project is solo. The simulated brief and automated tests do not establish human feedback or final customer acceptance.

Use fictional records only. A completed repair means the work is finished. There is no collection timestamp, payment processing or public rider access. History shows the final record without a log of previous estimates.

## Review 2 — First Working Slice

[Run the app](#run-locally) · [Flask source](app.py) · [Test output](review-2-checks.txt) · [Customer notes](customer-kit/CUSTOMER-NOTES.md)

**Changed** — Staff can now register a walk-in, copy the generated tag, and look up a pending inquiry by ID or rider. The receipt and queue read the same SQLite record. The preferred day is optional and makes no booking.

**Checked** — Ten pytest cases passed. In Chrome, submitting a blank problem kept the queue at two bikes and focused the missing field. Correcting it created BB-0003. Refresh kept three records. After a separate Flask process reopened the same file, searching that tag found one city bike with “Wheel noise.” The [browser test](browser_check.py) expanded it by keyboard. The Search label originally wrapped, so the button now keeps its width. Checks at 320, 390, 768 and 1280 pixels verified the button height and no page overflow. These were browser viewports on a computer.

**Next** — Connect decisions, required estimates, calendar and History to the queue. Full repair completion is still pending.

![Saved city bike with the matching queue entry expanded](review-2.png)

### Design experiment

For intake, I needed to distinguish a whitespace-only problem from an actual description. Codex compared an inline length check with a reusable form validator in [test_pattern_comparison](test_app.py). Both rejected empty, spaces and 241 characters and accepted one and 240 characters. The app uses the shared validator because it also returns field-specific messages and preserves other entries when something fails. A separate class per rule would add little for five fields. The transition comparison from the original plan belongs with the decision actions in the next build.

### Contribution and review

I chose staff intake, requested the immediate tag number instead of collecting phone numbers, and made the model and preferred day optional. Codex implemented and tested this slice based on those decisions. Maya Chen is a simulated customer. I worked independently and have no teammate check or real classmate feedback yet.

**Peer task** — Register a fictional walk-in with no preferred day, write down the tag and find that bike after a restart. Report the first confusing step in a [GitHub issue](https://github.com/timothyson39-wq/bench-and-bolt/issues/new). The observation and retry are pending.

### Run locally

Download and extract the [repository ZIP](https://github.com/timothyson39-wq/bench-and-bolt/archive/refs/heads/main.zip). From the extracted folder, use Python 3.11+ with SQLite 3.37+ in Windows PowerShell.

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
~~~

Open http://127.0.0.1:5182 locally. On Linux or macOS use python3 and .venv/bin/python instead. Use fictional data only. Ctrl+C stops the app. Run the last command again to reopen the same instance/shop.sqlite file. Keep this staff prototype on loopback.

Run the following from the same folder. The optional browser check uses installed Google Chrome, launches a separate server on port 5183 with temporary records and refreshes the Review 4 receipt screenshot.

~~~powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe browser_check.py
~~~

## Review 1 — Plan

Two bikes come in under one rider’s name. Which one needs work? An employee reads the tag on the bike and opens the matching request. That lookup is why the shop needs a unique ID at intake.

[Four user stories](SPEC.md) · [System design and desk sketch](design/README.md) · [Simulated customer notes](customer-kit/CUSTOMER-NOTES.md) · [Check results](design/results.txt)

**Changed** — I chose walk-in intake and connected the bike tag to a searchable record. I separated the rider’s preferred day from the estimate staff enter after accepting a job.

**Checked** — An AI-assisted SQLite experiment rejected nine invalid writes without changing stored records. Reopening the database preserved all four statuses and a completed repair with a zero fee. [Reproduce the check](design/README.md#reproduce-the-design-check).

**Next** — Build the intake form, ID confirmation and queue. Submit an invalid request and restart the app to verify the original entry survives. This review covers planning and a database experiment. There is no running web app yet.

### Why staff intake

[Maya Chen’s fictional brief](customer-kit/scenarios/repair-shop.md) describes inquiries scattered across messages and paper. Rider self-service would let staff read requests later, but a vague description could leave the mechanic guessing. I chose staff intake because employees can inspect the bike and ask questions directly, even though they have to type the details.

I initially suggested appointments. A preferred day lets the rider express a preference without committing the shop to a slot. I also questioned why we should record a decision we already explained in person. Keeping declined requests in History lets the next shift see what happened.

### Responsibilities

| Work | Owner | Task for a second reviewer |
| --- | --- | --- |
| Intake and tag | timothyson39-wq | Match two bikes under one name by ID |
| Calendar and History | timothyson39-wq | Check date counts and find a closed request after restart |
| Decisions and pickup | timothyson39-wq | Try skipping review and compare an omitted fee with $0 |

I am working solo. No separate teammate is assigned to these checks. I proposed the calendar, tag lookup and repair summary and approved the four stories. Codex simulated Maya using the [course kit](https://keithwilliams.org/is218-studio/projects/customer-simulator.html), organized the stories, drafted the design and ran the database experiment.

### Classmate review

**Pending.** [Open the desk sketch](design/README.md#desk-sketch) and try this task without coaching.

> You see tag BB-0042. Identify the bike, explain the next step and say whether the rider can count on Friday. Where did you hesitate?

Record the observation in a [GitHub issue](https://github.com/timothyson39-wq/bench-and-bolt/issues/new). Respond with a decision to act, investigate, defer or decline and explain why. Link any revision and check. Ask the reviewer to retry before closing. No human feedback or retest has occurred.

[Product brief](https://keithwilliams.org/is218-studio/projects/group.html) · [Canvas assignment](https://njit.instructure.com/courses/70712/assignments/769202)
