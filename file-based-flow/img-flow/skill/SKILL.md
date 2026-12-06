---
name: img-flow
description: "Use when the user asks to make an image. Runs img-flow, then asks yes or no."
---
# img-flow

Makes one image through img-flow. The flow does the work; you only start it and pass on the user's answer.

## Procedure

1. Run this with the terminal tool, with the user's description in the quotes:
   `"{PYTHON}" "{FLOW}" run --no-ask "<the user's description>"`
2. The output ends with one of these lines:
   - `WAITING <job> <image path>`: tell the user the image path and ask: "Keep it? Answer yes, or tell me what is wrong."
   - `STOP <job>: <reason>`: tell the user the reason. Stop.
3. When the user answers:
   - yes: run `"{PYTHON}" "{FLOW}" yes <job>` and give the path from the `DONE` line.
   - anything else: run `"{PYTHON}" "{FLOW}" no --no-ask <job> "<their words>"`, then go back to step 2.

## Pitfalls

- Do not judge the image yourself, and do not answer for the user.
- Do not edit files in the job folder and do not make the image with another tool.
