# Week 5 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **TODO** \
SUNet ID: **TODO** \
Citations: **TODO**

This assignment took me about **TODO** hours to do. 


## YOUR RESPONSES
### Automation A: Warp Drive saved prompts, rules, MCP servers

a. Design of each automation, including goals, inputs/outputs, steps
> **Task 7 — Robust error handling and response envelopes.** Goal: make every API response follow a consistent JSON envelope so the frontend and tests can rely on a single shape. Inputs: the existing bare-object responses from `/notes` and `/action-items` routers. Outputs: all success responses wrapped in `{"ok": true, "data": ...}`, all errors wrapped in `{"ok": false, "error": {"code": "...", "message": "..."}}`. Steps: (1) created `backend/app/utils/responses.py` with `success()` and `error()` helpers, (2) added global exception handlers in `main.py` for `HTTPException` and `RequestValidationError`, (3) updated every router endpoint to return via `success()`, (4) updated tests to assert envelope shapes.
>
> Used a Warp Drive saved prompt/rule to instruct the agent to apply the envelope pattern consistently across all endpoints and generate matching tests.

b. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before:** Each endpoint returned raw Pydantic dicts. Errors came back as FastAPI's default HTML/JSON depending on the exception type. A developer would need to manually wrap each endpoint, add try/except blocks, and write repetitive boilerplate.
>
> **After:** A single Warp agent prompt applied the envelope pattern across all routers, added the global handlers, created the utility module, and updated tests — all in one pass. Manual effort reduced from touching ~6 files individually to reviewing agent output.

c. Autonomy levels used for each completed task (what code permissions, why, and how you supervised)
> Gave the agent file-read and file-write permissions so it could read existing router code, create `utils/responses.py`, and edit `main.py` and both routers. Command execution was allowed for running `make test` and `make lint` to validate changes. Supervised by reviewing diffs before committing.

d. (if applicable) Multi‑agent notes: roles, coordination strategy, and concurrency wins/risks/failures
> N/A for this automation — single-agent workflow.

e. How you used the automation (what pain point it resolves or accelerates)
> Eliminates the tedious, error-prone process of manually wrapping every endpoint in a consistent envelope and keeping error formats in sync. The saved prompt ensures the same pattern is applied uniformly, which is especially valuable as new endpoints are added.



### Automation B: Multi‑agent workflows in Warp 

a. Design of each automation, including goals, inputs/outputs, steps
> **Task 8 — List endpoint pagination for all collections.** Goal: add `page` and `page_size` query params to `GET /notes/` and `GET /action-items/`, returning `{"items": [...], "total": N}` inside the envelope. Ran this task concurrently with Task 7 using a second Warp agent in a separate tab. Steps: (1) Agent added `page` (default 1, ge=1) and `page_size` (default 10, le=100) query parameters via FastAPI `Query`, (2) applied SQLAlchemy `.offset()` / `.limit()` to both list endpoints, (3) computed total count and returned it alongside the paginated items, (4) updated tests to verify paginated response structure.

b. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before:** Both list endpoints returned all rows with no limit. A developer would sequentially implement pagination in one router, copy the pattern to the other, then write tests — typically a serial, ~30-minute task.
>
> **After:** A dedicated Warp agent handled the entire pagination feature in one tab while Task 7 was being worked on in another tab simultaneously. Total wall-clock time for both tasks was roughly the time of the longer task alone.

c. Autonomy levels used for each completed task (what code permissions, why, and how you supervised)
> Same permissions as Automation A: file-read, file-write, and command execution (for `make test`). The pagination changes were confined to `routers/notes.py`, `routers/action_items.py`, and their test files, so the blast radius was small. Reviewed the agent's diffs before accepting.

d. (if applicable) Multi‑agent notes: roles, coordination strategy, and concurrency wins/risks/failures
> **Roles:** Agent 1 (Tab 1) owned Task 7 (envelopes/error handling). Agent 2 (Tab 2) owned Task 8 (pagination). Both tasks touched the same router files, so coordination was needed.
>
> **Strategy:** Task 7 was started first because it changed the response shape that Task 8 would depend on. Task 8 was kicked off once the envelope helpers (`success()`) were committed, so Agent 2 could build on them.
>
> **Wins:** Parallelism cut wall-clock time — tests and linting for both tasks ran concurrently.
>
> **Risks/failures:** Both agents edited `notes.py` and `action_items.py`. Merge conflicts were possible if run fully in parallel on the same worktree. Mitigated by sequencing the commits (envelopes first, pagination second) and reviewing diffs carefully.

e. How you used the automation (what pain point it resolves or accelerates)
> Multi-agent coordination solves the bottleneck of serial task execution. Instead of finishing one feature end-to-end before starting the next, two independent (but related) features progressed in parallel. This is especially useful for small, well-scoped tasks like these where the main cost is boilerplate rather than design complexity.


### (Optional) Automation C: Any Additional Automations
a. Design of each automation, including goals, inputs/outputs, steps
> TODO

b. Before vs. after (i.e. manual workflow vs. automated workflow)
> TODO

c. Autonomy levels used for each completed task (what code permissions, why, and how you supervised)
> TODO

d. (if applicable) Multi‑agent notes: roles, coordination strategy, and concurrency wins/risks/failures
> TODO

e. How you used the automation (what pain point it resolves or accelerates)
> TODO

