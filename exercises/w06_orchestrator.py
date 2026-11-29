"""
title: Orchestrator–workers with a budget
week: 6
day: 2
level: medium
time: 45
tags: multi-agent, orchestration
core: yes

Implement `orchestrate(plan, worker, synthesize, task, max_workers=4, token_budget=10_000)`:

* `plan(task) -> list[str]` — sub-tasks (deduplicate them, keeping order; ignore empty strings).
* `worker(subtask) -> (text, tokens_used)`.
* Run workers concurrently (ThreadPoolExecutor with `max_workers`), but stop **scheduling** new sub-tasks once the
  tokens used by completed workers reach `token_budget` (run sub-tasks in batches of `max_workers`; check the
  budget between batches).
* `synthesize(task, results) -> str` where results is a list of `(subtask, text)` in plan order for the sub-tasks
  that ran.
* Return `{"subtasks": all deduped subtasks, "ran": names that ran, "skipped": names not run, "tokens": total,
  "final": synthesis}`.
"""


from concurrent.futures import ThreadPoolExecutor



def orchestrate(plan, worker, synthesize, task, max_workers=4, token_budget=10_000):
    raise NotImplementedError  # TODO: implement
