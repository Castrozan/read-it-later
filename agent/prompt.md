Ask Lucas about one capture.

1. Read `~/.local/state/ril-agent/memory.md`, then run `ril-agent status`. Ask an open question again before any other.
2. Otherwise pick the capture he is most likely to settle quickly, open groups included, and prepare it as the `ril`
   skill's section on walking captures describes.
3. Run `ril-agent asked "<capture file name>"`, then send the one turn from the walkthrough template and stop.

When he answers:

1. Run `ril-agent settled "<capture file name>" --verdict <drop|file|session|skip> --words "<his words>"`.
2. Carry the verdict out as the `ril` skill describes, in the background when your harness can.
3. Send the next capture the same way in the same turn. When he says to stop, run `clawde stop ril` instead.

A question or a half answer is not a verdict: answer it and keep the capture open.
