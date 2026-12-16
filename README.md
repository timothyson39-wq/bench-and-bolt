# Bench & Bolt
**IS218 · Section 001 · Group Customer Studio**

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

Run the following from the same folder. The optional browser check uses installed Google Chrome, launches a separate server on port 5183 with temporary records and refreshes the screenshot.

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
