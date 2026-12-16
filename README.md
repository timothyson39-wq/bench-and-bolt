# Bench & Bolt
**IS218 · Section 001 · Group Customer Studio**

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
