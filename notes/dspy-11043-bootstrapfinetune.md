# dspy #11043: BootstrapFinetune predictor matching (reviewed 2026-12-08)

PR: stanfordnlp/dspy#11043 · Issue: #11037 · My review: request changes (a crash regression)

## Background concepts

- **DSPy** lets you build LLM programs from **modules** instead of hand-written prompts. Each LLM call inside a module is a **predictor**, e.g. `dspy.Predict("question->answer")`.
- **Signature:** the input → output contract of a predictor (`question -> answer`). It can be a string or a class.
- **Trace:** when a program runs, DSPy records an ordered list of `(predictor, inputs, outputs)` entries, one per LLM call.
- **BootstrapFinetune:** runs a *teacher* program over your training set, keeps the runs your metric approves, and turns each trace entry into a chat example for **fine-tuning** the LM behind a predictor. You get a smaller or cheaper model trained on good examples.
- **multitask:** `True` pools every predictor's examples into one fine-tune. `False` gives each predictor its own dataset and its own fine-tune job.

## The bug (before)

With `multitask=False`, predictor *i* took **trace entry number *i***. That works only if every run calls every predictor exactly once, in the same order. Agents branch (skip a step) and loop (call a step twice). Then the entries shift:
- predictor A's dataset gets B's answers, so A is fine-tuned on the wrong task;
- a repeated call is dropped.

## The PR (after)

The PR matches each trace entry to the predictor that actually made the call. That's the right idea, but there are two bugs:
1. `target_pred = teacher.predictors()[pred_ind]` uses the **raw** `teacher` argument, which defaults to `None`, so the default call crashes with `AttributeError`. A list of teachers crashes too. It should use the prepared `teachers`; `prepare_teacher(student, None)` returns the student.
2. The fallback `trace_pred.signature == target_pred.signature` is True for **two different predictors built from the same Signature class**. So their training data gets merged, which is the very bug the PR is fixing, in a new form.

## What a correct fix looks like

- Match by **identity** (`trace_pred is target_pred`), against the right teacher's predictor at that index. Alternatively, map predictors by name with `named_predictors()`.
- Remove the signature fallback.
- Add regression tests: a skipped predictor, a predictor called twice, a same-signature pair, `teacher=None`, and a list of teachers.

## Lessons

- **Identity vs equality.** `is` asks "the same object?"; `==` asks "equal value?". When you need a specific instance, equality is too loose.
- **Check the default arguments.** The PR was tested only by reading the code. The most common call, `compile(student, trainset)` with no teacher, was the one that broke.
- An automated reviewer bot (Greptile) flagged the same two issues. A human review adds value by **proving** them with a repro.
