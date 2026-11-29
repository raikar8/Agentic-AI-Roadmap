"""
title: A router workflow with a fallback
week: 3
day: 4
level: easy
time: 30
tags: workflows, routing
core: no

Implement `route(classify, handlers, request, fallback="general")`:

* `classify(prompt) -> str` is a model call; build a prompt listing the labels (the keys of `handlers`) and the
  request, and ask for exactly one label.
* Parse the reply robustly: case-insensitive; the **first label mentioned** in the reply wins (by position in the
  reply); if none is mentioned use `fallback` (which must be a key of `handlers`).
* Call the chosen handler with the request and return `(label, handler_output)`.
"""






def route(classify, handlers, request, fallback='general'):
    labels = list(handlers)
    reply = classify("Classify this request into exactly one of: " + ", ".join(labels) +
                     ". Answer with the label only.\n\nRequest: " + request).lower()
    hits = [(reply.find(l.lower()), l) for l in labels if l.lower() in reply]
    label = min(hits)[1] if hits else fallback
    return label, handlers[label](request)
