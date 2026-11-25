# C's cross-annotations on B's personal transcript

Reviewer: LI Runyao / 60671980, C. Reviewee: 袁舞扬 / 60211808, B.
Review date: 2026-11-21, Asia/Shanghai. Reviewed version: main b88ac95021c65022bf6536108ea055c98292113e.

## C-B01 Make the cost-config criterion distinguish before and after the change

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L164).

1. On 2026-11-21 I read B's Session 1 Turn 2 and Annotation 01.

2. B rejected a criterion that only required not exceeding the existing loop cap, and required the effective config to change from 20/20/5 to 8/8/3.

3. This matches COST-01's verifiable requirement; config correctness and the actual token change must be verified separately.

4. I endorse this rejection and the target-config check, and suggest the final report continue to keep the real cost comparison, avoiding equating the config value with the saving effect.

## C-B02 Turn a task description into checkable invariants

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L210).

1. On 2026-11-21 I read B's Session 1 Turn 3 and its subsequent output.

2. B turned the work task "the rules must be explicit" into system constraints such as the rating vocabulary, the position cap, the date mismatch and the ban on LLM self-check, and the agent also pointed out that the position-cap value is still missing.

3. INV-01/02/03 should describe checkable system behavior under given inputs; business thresholds need an explicit source.

4. I endorse this rewrite direction, and suggest continuing to keep the cap's config source, the rejection of a default position and the corresponding negative cases traceable, without treating example thresholds as the actually effective config.

## C-B03 Distinguish preventing future data from rejecting stale input

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L277).

1. On 2026-11-21 I read the second item of B's Session 1 Turn 4 and Annotation 04.

2. This instruction clearly distinguishes date_window's future-date clipping from the decision layer's stale-data rejection, and does not directly reuse the former as the latter.

3. The current INV-03 source also states the two differ; this is a necessary semantic boundary to prevent passing tests against the wrong mechanism.

4. I endorse this distinction, and suggest the evidence link this instruction and keep the two mechanisms' distinct responsibilities in the requirement and tests.

## C-B04 Historical agent output is not the post-freeze final requirement

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L334).

1. On 2026-11-21 I compared B's Session 1 Turn 5 final output with main's requirements.yaml.

2. In the session output FR-04 is position parsing and FR-05 is decision metadata, while the current frozen YAML's FR-04 is token metering and FR-05 is the guard.

3. Implementation and acceptance should follow the frozen PRD; there needs to be a clear version relationship between the historical draft and the final requirement.

4. I suggest B add a note or version pointer from that draft to the finally adopted version; keeping the original transcript unchanged, the current implementation and acceptance reference main's final PRD.

## C-B05 Correct the acceptance unit with measurement evidence and protect a teammate's record

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L408).

1. On 2026-11-21 I read B's Session 2, the diff and Annotation 08.

2. B used the distinction between rounds and calls and the old batch's bimodal distribution to explain changing from a per-run threshold to a ten-sample mean and median, while requiring that C's baseline original line be kept and a new field added.

3. This reflects COST-01's comparability and the single-file ownership governance, but the session's 09-01 numbers belong only to the historical stage and should not be directly treated as the current active baseline.

4. I endorse using evidence to drive the requirement revision and keeping the original records, and suggest the final evaluation note the adoption time of each version, to avoid treating an old-metric migration as an optimization gain.

## C-B06 Distinguish an annotation's self-description from the presented original round-trip

Source: [the corresponding paragraph in B's transcript](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/transcripts/60211808-%E8%A2%81%E8%88%9E%E6%89%AC.md#L551).

1. On 2026-11-21 I read B's Annotation 08 and looked back at the prompt and diff shown in Session 2.

2. The annotation self-describes that the agent's rewrite of the baseline original line was rejected, while the current body shows the result with that line kept unchanged, and does not include the rejected previous output.

3. An intervention in the transcript should be locatable to the original instruction, the rejected output and the subsequent result.

4. Suggest adding the message locator or attachment of the previous output, keeping the currently shown correct diff.

The architecture and implementation checks are in [C-PEER-REVIEW-B.md](C-PEER-REVIEW-B.md). The original material SHA is in [C-REVIEW-SOURCE-INDEX.json](C-REVIEW-SOURCE-INDEX.json).
