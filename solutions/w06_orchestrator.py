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
    subs, seen = [], set()
    for s in plan(task):
        s = s.strip()
        if s and s not in seen:
            seen.add(s)
            subs.append(s)
    results, tokens, i = [], 0, 0
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        while i < len(subs) and tokens < token_budget:
            batch = subs[i:i + max_workers]
            outs = list(ex.map(worker, batch))
            for s, (text, used) in zip(batch, outs):
                results.append((s, text))
                tokens += used
            i += len(batch)
    ran = [s for s, _ in results]
    return {"subtasks": subs, "ran": ran, "skipped": subs[len(ran):], "tokens": tokens,
            "final": synthesize(task, results)}
