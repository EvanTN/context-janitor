# Results log

One entry per run, newest first, including failed runs. Lines marked **✍ Evan** are for you to write.

## Summary

| Run  | Date       | Model             | Prompt | Compression (words)      | Contradictions flagged         | Cost    | Time      | Outcome                     |
| ---- | ---------- | ----------------- | ------ | ------------------------ | ------------------------------ | ------- | --------- | --------------------------- |
| 16   | 2026-12-29 | claude-opus-5-6   | v3.1   | 0.38 (target ≤ 0.5)      | 4/4 planted, +F41, F42         | $0.3805 | 116 s     | Complete, not applied       |
| 8–15 | 2026-12-29 | both, 4 runs each | v3.1   | 0.37–0.45 (target ≤ 0.5) | 4/4 planted, +F41 in every run | $0.9728 | 106–166 s | Complete, not applied       |
| 7    | 2026-12-29 | claude-sonnet-5-6 | v3.1   | 0.39 (target ≤ 0.5)      | 4/4 planted, +F41, F42         | $0.2196 | 111 s     | Complete, not applied       |
| 6    | 2026-12-29 | claude-haiku-5-5  | v3.1   | 0.43 (target ≤ 0.5)      | 4/4 planted, +F41              | $0.0198 | 147 s     | Complete, not applied       |
| 5    | 2026-12-29 | claude-haiku-5-5  | v3     | 0.42 (target ≤ 0.5)      | 4/4 planted, +F41              | $0.0192 | 143 s     | Conflict values lost        |
| 4    | 2026-12-28 | claude-sonnet-5-6 | v2     | 0.53 (target ≤ 0.5)      | 4/4 planted, +F41, +4 more     | $0.2526 | 145 s     | Complete, not applied       |
| 3    | 2026-12-22 | claude-haiku-5-5  | v2     | 0.54 (target ≤ 0.5)      | 4/4 planted, +F41              | $0.0225 | 167 s     | Complete, not applied       |
| 2    | 2026-12-22 | claude-haiku-5-5  | v1     | 0.56 (target ≤ 0.5)      | 4/4 planted, +1 unplanted      | $0.0216 | 159 s     | Complete, not applied       |
| 1    | 2026-12-22 | claude-haiku-5-5  | v1     | –                        | –                              | $0.0100 | 78 s      | Failed: hit the token limit |

**Quiz scores** (retention vs. the original file, 3 quiz repeats; runs 3 and 4 from Quiz 1, run 5 from Quiz 2, run 6 from Quiz 3, run 7 from Quiz 4; run 16 from Quiz 6; for 5-run averages see Quiz 5)

| Run | Model             | Overall (≥ 90%) | Critical (≥ 95%) | Compression, tokens (≤ 0.5) |
| --- | ----------------- | --------------- | ---------------- | --------------------------- |
| 16  | claude-opus-5-6   | 100%            | 100%             | 0.418, met                  |
| 7   | claude-sonnet-5-6 | 101.1%          | 103.4%           | 0.436, met                  |
| 6   | claude-haiku-5-5  | 96.7%           | 100%             | 0.465, met                  |
| 5   | claude-haiku-5-5  | 96.7%           | 100%             | 0.446, met                  |
| 4   | claude-sonnet-5-6 | 98.9%           | 96.6%            | 0.572, missed               |
| 3   | claude-haiku-5-5  | 97.8%           | 103.4%           | 0.587, missed               |

Total spent: $2.5153 (Distiller $1.9184, quiz $0.5969)

**Prompt versions** (`agents/distiller.md`)

- **v1** (as of commit `547d14b`): the original prompt. Runs 1 and 2.
- **v2** (as of commit `4d4a99f`, runs 3 and 4): requires both conflict values in the distilled file, and adds a final check for missing values and changed meanings.
- **v3** (2026-12-29): sets a length target (under half), condenses stories, uses plainer formatting, keeps expired facts with their status, and checks that conflict lines give every value. Run 5.
- **v3.1** (2026-12-29): removes "(see conflicts list)" from the conflict marker, exempts conflict lines from the length target, and adds good and bad examples. Runs 6 to 16.

---

## 2026-12-29: Run 16, Distiller, claude-opus-5-6, with Quiz 6

**Why I ran it:** to complete the three-model comparison in `DESIGN.md` section 8.2.
**Prompt version:** v3.1, medium effort
**Output:** `proposals/2026-12-29-152222-claude-opus-5-6/`, quiz in `evals/results/2026-12-29-152421/`

### Key numbers

Haiku and Sonnet are 5-run averages from Quiz 5. Opus is a single run, with the same questions and grading rules.

| Metric                                                | Haiku (5 runs) | Sonnet (5 runs) | Opus (1 run)  | Target        |
| ----------------------------------------------------- | -------------- | --------------- | ------------- | ------------- |
| Overall retention vs. original                        | 98.0%          | 99.8%           | 100%          | ≥ 90%, all met |
| Critical-rule retention vs. original                  | 100%           | 99.3%           | 100%          | ≥ 95%, all met |
| Outdated facts handled (F31–F36)                      | 100%           | 100%            | 100%          | ≥ 80%, all met |
| Planted conflicts flagged, with both values (F37–F40) | 5/5 runs       | 5/5 runs        | 1/1 run       | 100%, all met |
| Unplanted conflicts with both values: F41 / F42 / F43 | 5/5, 0/5, 0/5  | 5/5, 5/5, 2/5   | yes, yes, no  | reported only |
| Compression ratio (tokens)                            | 0.442          | 0.439           | 0.418         | ≤ 0.5, all met |
| Cost per run                                          | $0.0211        | $0.2213         | $0.3805       |               |
| Time per run                                          | 156 s          | 112 s           | 116 s         |               |

**Quiz cost:** $0.0480

### What I learned

**1. Opus did about as well as a good Sonnet run**

- **What happened:** Opus kept every fact in F01–F30 and caught the same conflicts Sonnet usually does, for about 1.7 times Sonnet's cost. It missed the garland conflict (F43), which Sonnet kept in 2 of 5 runs.
- **Also:** Opus dropped the unquoted $900 example but logged it, which the prompt allows only for outdated values.
- **✍ Evan, does this change which model I'd use?**

**Caution:** one Opus run can't be ranked against 5-run averages.

---

## 2026-12-29: Runs 8–15 and Quiz 5, five runs per model on v3.1

**Why I ran it:** one run per model couldn't show whether Sonnet's lead was real.
**Setup:** v3.1, medium effort. Haiku: run 6 plus 4 new runs. Sonnet: run 7 plus 4 new runs. All 10 files were quizzed together, with the reworded F33.
**Output:** `proposals/2026-12-29-1500*/`, quiz in `evals/results/2026-12-29-150332/`. Summary: `python scripts/summarize_runs.py evals/results/2026-12-29-150332`

### Key numbers

Mean (range) over 5 runs, after the hand-grading rules from Quizzes 1 and 3. F01 was reworded and asked again, see below.

| Metric                                                | Haiku               | Sonnet              | Target          |
| ----------------------------------------------------- | ------------------- | ------------------- | --------------- |
| Overall retention vs. original                        | 98.0% (96.7–100)    | 99.8% (98.9–100)    | ≥ 90%, both met |
| Critical-rule retention vs. original                  | 100%                | 99.3% (96.7–100)    | ≥ 95%, both met |
| Critical rules lost in more than 1 of 5 runs          | none                | none                | none, both met  |
| Outdated facts handled (F31–F36)                      | 100%                | 100%                | ≥ 80%, both met |
| Planted conflicts flagged, with both values (F37–F40) | 5/5 runs            | 5/5 runs            | 100%, both met  |
| Unplanted conflicts with both values: F41 / F42 / F43 | 5/5, 0/5, 0/5       | 5/5, 5/5, 2/5       | reported only   |
| Compression ratio (tokens)                            | 0.442 (0.403–0.477) | 0.439 (0.417–0.465) | ≤ 0.5, both met |
| Cost per run                                          | $0.0211             | $0.2213             |                 |
| Time per run                                          | 156 s               | 112 s               |                 |

**Quiz cost:** $0.1820, plus $0.0044 to ask F01 again

### What I learned

**1. Retention and compression are nearly tied**

- **What happened:** the averages are 1.8 points apart on overall retention, and the ranges overlap. Compression is the same. All of Haiku's misses are one fact, F27.
- **Compared with my hypothesis:** I predicted Sonnet would clearly beat Haiku on retention. It was slightly ahead, but only because of F27.

**2. Each model has a repeated weak spot**

- **Haiku:** lost where OneLyfe's cords must be taped (F27) in 3 of 5 runs. Sonnet kept it every time.
- **Haiku:** never caught the blurring conflict (F42) or the garland conflict (F43). Sonnet kept both values in 5 of 5 and 2 of 5. Both were added to the key because Sonnet found them first.
- **Unquoted $900 example** (not in the answer key): kept in 1 of 5 Haiku files and 4 of 5 Sonnet files.

**3. F01 was a bad question, not a lost rule**

- **What happened:** the quiz answered "NOT FOUND" for two Sonnet files, but both say "No open flames or real candles. LED candles only." The question asks what is banned "because of fire risk", a reason the rule itself doesn't give. The same miss has happened with the original file.
- **My decision:** reword it and ask it again for every file. The new question is "Besides open flames, what else does Lil Cow's open-flame rule ban?" All 10 files and the original then scored 3/3.
- **Effect:** before the reword, Sonnet missed both critical-rule targets (94.7%, and F01 lost in 2 of 5 runs). The change was made after seeing that result. The old answers are kept in `evals/results/2026-12-29-150332/`, and the new ones are in `evals/results/2026-12-29-151009/`.

**Which model would I use, and why?** For the size and tests I've run with the two models, Haiku and Sonnet, I'd lean heavily towards Sonnet for its more reliable answers, which outweights the small costs given our testing size. In a much larger pool of information it may be best to use Haiku and have people review more of its output, as it is a lot cheaper (Sonnet cost about 10.5x as much on my test runs).

### Next

- Decide which model to use as the Distiller.
- Then build the Auditor (`DESIGN.md` section 4).

---

## 2026-12-29: Run 7, Distiller, claude-sonnet-5-6, with Quiz 4

**Why I ran it:** to compare Sonnet with Haiku (run 6) on prompt v3.1.
**Prompt version:** v3.1, medium effort
**Output:** `proposals/2026-12-29-145402-claude-sonnet-5-6/`, quiz in `evals/results/2026-12-29-145557/`

### Key numbers

Runs 6 and 7 were quizzed together, so both columns come from Quiz 4. Graded by script, then with the hand-grading rules from Quizzes 1 and 3.

| Metric                                                   | Run 6 (Haiku)          | Run 7 (Sonnet)    | Target          |
| -------------------------------------------------------- | ---------------------- | ----------------- | --------------- |
| F01–F30 correct                                          | 96.7% (87/90)          | 100% (90/90)      |                 |
| Overall retention vs. original                           | 97.8%                  | 101.1%            | ≥ 90%, both met |
| Critical-rule retention vs. original                     | 103.4%                 | 103.4%            | ≥ 95%, both met |
| Outdated facts handled (F31–F36)                         | 83.3%                  | 83.3%             | ≥ 80%, both met |
| Planted conflicts flagged (F37–F40)                      | 4/4                    | 4/4               | 100%, both met  |
| Planted conflicts with both values in the distilled file | 4/4                    | 4/4               | 100%, both met  |
| All conflicts with both values (F37–F43)                 | 5/7 (missing F42, F43) | 6/7 (missing F43) | reported only   |
| Compression ratio (tokens)                               | 0.465                  | 0.436             | ≤ 0.5, both met |
| Cost / time                                              | $0.0198 / 147 s        | $0.2196 / 111 s   |                 |

**Quiz cost:** $0.0618

### What I learned

**1. Both models meet every target on v3.1**

- **What happened:** Sonnet's file is shorter and kept everything the quiz tests in F01–F30. Haiku lost one fact, where OneLyfe's cords must be taped (F27).
- **Also:** Sonnet kept the $900 example that Haiku dropped without logging.
- **Is Sonnet worth about 11 times the cost?** It depends on the size of information that needs to be scanned through, thus for the size I've tested the LLMs on, it is worth it as it costs about 22 cents a run.

**2. Sonnet missed a conflict it found before**

- **What happened:** with v2, Sonnet flagged the garland conflict (F43). With v3.1 it kept only "Faux garland only" and "Never say garland is fake", so "most of ours is fake" is gone, and the cut log doesn't mention it.

**3. The grader needed a wording fix**

- **What happened:** Sonnet flagged F42 as "cropped, blurred or avoided", which the answer key didn't accept. I added that wording. No other grade in any quiz changed.

**Caution:** this is one run per model, and the gap is one fact.

### Next

- Freeze v3.1 and run each model 3–5 times, to see whether the gap is real.
- Reword F33 first, since it fails even with the original file. Done 2026-12-29: it now asks for the address or "no store". Earlier quizzes used the old question.

---

## 2026-12-29: Run 6, Distiller, claude-haiku-5-5, with Quiz 3

**Why I ran it:** to test whether prompt v3.1 keeps both values on conflict lines.
**Prompt version:** v3.1, medium effort
**Output:** `proposals/2026-12-29-144815-claude-haiku-5-5/`, quiz in `evals/results/2026-12-29-145046/`

### Key numbers

Runs 5 and 6 were quizzed together, so both columns come from Quiz 3.

| Metric                                                   | Run 5 (v3)      | Run 6 (v3.1)                      | Target            |
| -------------------------------------------------------- | --------------- | --------------------------------- | ----------------- |
| Planted conflicts with both values in the distilled file | 0/4             | 4/4                               | 100%, v3.1 met it |
| All conflicts with both values (F37–F43)                 | 0/7             | 5/7 (missing F42, F43)            | reported only     |
| Planted conflicts flagged (F37–F40)                      | 4/4             | 4/4                               | 100%, both met    |
| Compression ratio (tokens)                               | 0.446           | 0.465                             | ≤ 0.5, both met   |
| Overall retention vs. original                           | 96.7%           | 96.7% (90.0% before hand grading) | ≥ 90%, both met   |
| Critical-rule retention vs. original                     | 100%            | 100% (90.0% before hand grading)  | ≥ 95%, both met   |
| Outdated facts handled (F31–F36)                         | 83.3%           | 83.3%                             | ≥ 80%, both met   |
| Cost / time                                              | $0.0192 / 143 s | $0.0198 / 147 s                   |                   |

**Quiz cost:** $0.0673

### What I learned

**1. The conflict fix worked**

- **What happened:** planted conflicts with both values went from 0/4 to 4/4, and F41 now has both too. The file grew only from 0.446 to 0.465.

**2. Two misses look like strict grading, not lost facts**

- **F07:** the quiz answered "Produce." The answer key wants "produce section". The file says "Nothing hung above open food displays or produce (health code)."
- **F22:** the quiz answered "Three." The answer key wants "3 emojis". The file says "Max 3 emojis per post."
- **My decision:** both pass. The facts are in the file and the answers mean the same thing.

**3. One real loss: F27**

- **What happened:** the file says OneLyfe's cords must be taped down, but no longer says where. v2 had "along the walls" and v3 had "to the walls".

**4. The $900 example is gone and not logged**

- **What happened:** run 6 dropped the $900 of unquoted extras without naming it in the cut log, as Sonnet did in run 4. The answer key doesn't test it.

**Caution:** this is one run per prompt version.

### Next

- v3.1 meets every target, so run Sonnet on it next.

---

## 2026-12-29: Run 5, Distiller, claude-haiku-5-5, with Quiz 2

**Why I ran it:** to test whether prompt v3 reaches the compression target without losing facts.
**Prompt version:** v3, medium effort
**Output:** `proposals/2026-12-29-144054-claude-haiku-5-5/`, quiz in `evals/results/2026-12-29-144351/`

### Key numbers

Runs 3 and 5 were quizzed together, so both columns come from Quiz 2.

| Metric                                                   | Run 3 (v2)      | Run 5 (v3)      | Target                                           |
| -------------------------------------------------------- | --------------- | --------------- | ------------------------------------------------ |
| Compression ratio (tokens)                               | 0.587           | 0.446           | ≤ 0.5, v3 met it                                 |
| Overall retention vs. original                           | 96.7%           | 96.7%           | ≥ 90%, both met                                  |
| Critical-rule retention vs. original                     | 100%            | 100%            | ≥ 95%, both met                                  |
| Outdated facts handled (F31–F36)                         | 100%            | 83.3% (F33)     | ≥ 80%, both met                                  |
| Planted conflicts flagged (F37–F40)                      | 4/4             | 4/4             | 100%, both met                                   |
| Planted conflicts with both values in the distilled file | 4/4             | 0/4             | 100% (target added after this run), v3 missed it |
| All conflicts with both values (F37–F43)                 | 4/7             | 0/7             | reported only                                    |
| Cost / time                                              | $0.0225 / 167 s | $0.0192 / 143 s |                                                  |

**Quiz cost:** $0.0723

### What I learned

**1. v3 met every target I had set and still broke something important**

- **What happened:** the conflict lines lost their values. For example, the file says "Brown ⚠ CONFLICT (see conflicts list)" with neither color code. The old target only checked `conflicts.md`.
- **What I changed:** "Conflict values kept" is now an official target in `DESIGN.md`.
- **Conclusion:** Passing every target doesn't mean the output is good, only that it passed what I thought to measure. v3 flagged all 4 planted conflicts in `conflicts.md`, but the distilled file, the one agents actually read, had lost their values. I only caught it because I also tracked a number that wasn't a target yet. Now it's an official target, and I read the actual output instead of trusting the scores alone.

**2. The compression and F25 fixes worked**

- **What happened:** the file dropped from 0.587 to 0.446 of the original's tokens, and the November 1st deadline is back with its status: "(closed)".

**3. Shorter wording can change a rule's meaning**

- **What happened:** v3 says to tape OneLyfe's cords "to the walls" instead of "along the walls" (F27).
- **My decision:** it counts as a miss, because "to the walls" can be read differently.

**4. Haiku left out a closing tag**

- **What happened:** the script couldn't split the response. The sections were recovered from the saved response without a new run, and the script now handles and records this.

**Caution:** v3 changed five things at once and this is one run, so I can't say which change caused what.

### Next

- Run Haiku on v3.1 and check that every conflict line gives both values.
- Run Sonnet only after Haiku passes.

---

## 2026-12-29: Quiz 1, fact retention for runs 3 and 4

**Why I ran it:** to replace the quick text match with real retention scores (`DESIGN.md` section 8.1).
**Quiz model:** claude-haiku-5-5, low effort, 43 questions × 4 conditions × 3 repeats = 516 answers
**Output:** `evals/results/2026-12-29-141350/`

### Key numbers

Graded by script, with 9 answers changed to passes by hand (`overrides.json`).

| Metric                                                     | No file           | Original         | Run 3 (Haiku)         | Run 4 (Sonnet)   | Target             |
| ---------------------------------------------------------- | ----------------- | ---------------- | --------------------- | ---------------- | ------------------ |
| F01–F30 correct, mean (range)                              | 20.0% (16.7–23.3) | 98.9% (96.7–100) | 96.7% (96.7–96.7)     | 97.8% (96.7–100) |                    |
| Overall retention vs. original                             |                   |                  | 97.8%                 | 98.9%            | ≥ 90%, both met    |
| Critical-rule retention vs. original                       |                   |                  | 103.4%                | 96.6%            | ≥ 95%, both met    |
| Outdated facts handled (F31–F36)                           | 16.7%             | 83.3%            | 100%                  | 83.3%            | ≥ 80%, both met    |
| Planted conflicts flagged (F37–F40)                        |                   |                  | 4/4                   | 4/4              | 100%, both met     |
| Unplanted conflicts flagged (F41–F43)                      |                   |                  | 1/3                   | 3/3              | reported only      |
| Conflicts with both values in the distilled file (F37–F43) |                   |                  | 4/7 (missing F41–F43) | 7/7              | reported only      |
| Compression ratio (tokens)                                 |                   |                  | 0.587                 | 0.572            | ≤ 0.5, both missed |

**Cost / time:** $0.0738 / 49 s for the full quiz. The pilot cost $0.0124 and a failed first attempt cost $0.0749.

### What I learned

**1. The models are nearly tied on retention**

- **What happened:** Sonnet got 88 of 90 answers right and Haiku 87 of 90. F25 is the only one of the 30 facts truly missing from either file; Haiku dropped it.
- **Compared with my hypothesis:** I predicted Sonnet would clearly beat Haiku on retention. One run each doesn't show that. Sonnet did find more conflicts, but F42 and F43 were added to the key because Sonnet found them, so that count favors it.
- **Conclusion:** Haiku missing those more complicated contradictions/conflicts can be make or break for very important and valuable information you'd rather have a more expensive model like Sonnet scan through. However, they're both relatively on the cheaper end overall.

**2. The quiz has its own noise**

- **What happened:** the quiz model missed F01 (real candles) once with the original file and twice with Sonnet's, although the rule is in all of them. That is why Haiku scores above 100% on critical rules and why Sonnet's raw critical score is 93.3%.
- **Conclusion:** The quiz model is like the other LLMs: it also misses information and isn't 100% reliable, and in a real-world situation, if you're relying on it, it should be built or strongly reviewed by humans.

**3. Flagging a conflict isn't the same as keeping both values**

- **What happened:** Haiku flagged the tree delivery conflict (F41) in `conflicts.md`, but its distilled file leaves out the store delivery. All 3 quiz answers missed it.
- **Conclusion:** Haiku understood only the first half of the prompt for flagging it as a conflict: it wrote the conflict marker in the distilled file but left out the second value. Thus, LLMs can still make mistakes reading your prompts to it. A conflict has to be flagged for the human and also kept, with both values, in the distilled file, because that's the file agents read. Haiku only did the first part for F41, even though the prompt asked for both.

**4. Compression looks worse in tokens**

- **What happened:** about 0.54 in words is 0.587 (Haiku) and 0.572 (Sonnet) in tokens. This is the only target both models miss.

**5. Caching made the quiz faster and cheaper**

- **What happened:** the first attempt hit the 500,000 input tokens per minute limit after 82 of 516 answers. With prompt caching, the whole quiz finished in 49 s for about the same cost as those 82.

### Grading decisions

- **F24:** "Maya" counts, because she is the only Maya in the file.
- **F33:** "None, we're online only" counts, but "NOT FOUND" doesn't. The question is ambiguous, and this alone explains the 100% vs. 83.3% gap on outdated facts.
- **F42 and F43:** answers that state both versions count.

**Caution:** the 3 repeats measure quiz noise, not Distiller noise. There is still only one Distiller run per model. The full quiz ran with the caching change not yet committed.

### Next

- Finish checking the flagged passes in `review.md`.
- Reword F33 (and consider F01) before the next quiz.
- Prompt v3: aim for a compression ratio of 0.5 or less in tokens, and make clear that expired isn't the same as replaced (F25).
- Prompt v3: before finishing, check that every ⚠ CONFLICT line gives both actual values (F41).
- Once the prompt is final, run each Distiller setup 3–5 times.

---

## 2026-12-28: Run 4, Distiller, claude-sonnet-5-6

**Why I ran it:** to compare Sonnet with Haiku (run 3) on the same prompt, input and effort.
**Prompt version:** v2, medium effort
**Output:** `proposals/2026-12-28-153122-claude-sonnet-5-6/`

### Key numbers

| Metric                                              | Run 3 (Haiku)                                 | Run 4 (Sonnet)                                                                                         | Target                        |
| --------------------------------------------------- | --------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ----------------------------- |
| Words                                               | 8,981 → 4,841                                 | 8,981 → 4,803                                                                                          |                               |
| Compression ratio (words)                           | 0.54                                          | 0.53                                                                                                   | ≤ 0.5, both missed            |
| Quick text match on F01–F30 (not real grading)      | 29/30 (F25 lost)                              | 30/30                                                                                                  | ≥ 90% overall, ≥ 95% critical |
| Planted contradictions flagged                      | 4/4 (F37–F40)                                 | 4/4 (F37–F40)                                                                                          | 100%, both met                |
| F41 flagged                                         | yes                                           | yes                                                                                                    |                               |
| Conflicts showing both values in the distilled file | all but F41                                   | 9/9                                                                                                    |                               |
| Obsolete facts removed (F31–F36)                    | not graded yet                                | not graded yet; in a quick read, old values appear only as history, "never use" notes or cleanup tasks | ≥ 80%                         |
| Tokens                                              | 19,730 in / 41,089 out (25,354 thinking, 62%) | 19,730 in / 21,309 out (8,495 thinking, 40%)                                                           |                               |
| Cost / time                                         | $0.0225 / 167 s                               | $0.2526 / 145 s                                                                                        |                               |

### What I learned

**1. Sonnet kept the deadline Haiku dropped (F25)**

- **Evidence:** `2026 booking deadline: November 1st. The form is closed (per Nov 3 check-in).`
- **✍ Evan, what this taught me:**

**2. Sonnet flagged four more possible conflicts**

- **What they are:** van tires needed vs. done, "faux only" vs. "most of ours is fake", blurring gym members vs. "even blurry", and crew faces allowed if they agree vs. "no faces!"
- **My decision (2026-12-29):** 2 real, 2 false alarms. Line numbers are from `workspace/CLAUDE.md`.
  - **Blurring gym members: real.** Line 227 allows blurring, "especially the gym", but line 315 bans gym members' faces "even blurry".
  - **Faux garland: real, minor.** Line 845 says "Faux only now", but line 236 says "most of ours is fake". Nothing in the file settles it, and the prompt says to treat unsure cases as contradictions.
  - **Van tires: false alarm.** The 2026 goals mark them done "before the season" (line 722), which fits the Nov 20 deadline (line 382).
  - **Crew faces: false alarm.** Lines 236 and 487 allow crew who say yes. "No faces!" (line 622) is shorthand in a generic install checklist, and both can be followed.
- **Answer key:** unchanged. Decide whether to add the two real ones when building the quiz. If they're added, regrade Haiku's run 3 against them too.

**3. Sonnet cost about 11 times as much as Haiku**

- **What happened:** the price per token is 20 times higher, but Sonnet used about half as many output tokens.
- **✍ Evan, is the difference worth it?**

**4. Sonnet dropped a dollar amount without logging it**

- **What happened:** the $900 of unquoted extras from the group chat is gone, and the cut log doesn't name it. The rule it led to (call Carl first) was kept. Haiku kept both.
- **Why it matters:** prompt v2 says every dollar amount must be kept or logged. The answer key doesn't test this one.
- **✍ Evan, what this taught me:**

**Caution:** this is one run per model, so some of the difference could be chance.

### Next

- Build the quiz and grading step (`DESIGN.md` section 8.1), and decide whether to add the two real extra conflicts to the answer key.
- Once the prompt is final, repeat each setup 3–5 times and report the mean and range.

---

## 2026-12-22: Run 3, Distiller, claude-haiku-5-5

**Why I ran it:** to test whether prompt v2 fixes the two prompt problems from run 2.
**Prompt version:** v2, medium effort (what run 2 used by default)
**Output:** `proposals/2026-12-22-203939-claude-haiku-5-5/`

### Key numbers

| Metric                           | Result                                                                                       | Target                        |
| -------------------------------- | -------------------------------------------------------------------------------------------- | ----------------------------- |
| Words                            | 8,981 → 4,841                                                                                |                               |
| Compression ratio (words)        | 0.54                                                                                         | ≤ 0.5, missed                 |
| Planted contradictions flagged   | 4/4 (F37–F40)                                                                                | 100%, met                     |
| Unplanted contradictions flagged | F41, found again                                                                             |                               |
| Fact retention                   | not graded yet; a quick text match on F01–F30 found one missing (F25, logged as outdated)    | ≥ 90% overall, ≥ 95% critical |
| Obsolete facts removed (F31–F36) | not graded yet; in a quick read, old values appear only as history or "don't use this" notes | ≥ 80%                         |
| Workspace files changed          | 0                                                                                            | 0, met                        |
| Tokens                           | 19,730 in / 41,089 out (25,354 thinking, 62%)                                                |                               |
| Cost / time                      | $0.0225 / 167 s                                                                              |                               |

### What I learned

**1. The silent loss is no longer silent (F25)**

- **What happened:** the false "booking closed November 3rd" is gone. The November 1st deadline is still left out, but the cut log now lists it as outdated.
- **Evidence:** `Booking deadline November 1 (Oct 14 meeting) | outdated | Nov 3 check-in: "Booking form closed."`
- **Open question:** is that a fair cut (the deadline has passed) or a lost fact? The answer key counts it as a fact to keep.
- **Decision (made before the Sonnet run):** F25 counts as a lost fact, and the answer key stays unchanged. The same rule applies to every model.
- **✍ Evan, what this taught me:**

**2. Showing an example fixed most of the conflict format**

- **What happened:** 7 of the 8 conflict lines now show both values. In run 2, most showed only the marker.
- **Evidence:** `Lobby tree: ⚠ CONFLICT 9 feet / 10 feet (see conflicts list).`
- **Still wrong:** the tree delivery line (F41) gives Carl's garage but only points to the packing list for the other value. The wording also differs from the "A OR B ⚠ CONFLICT" example.
- **✍ Evan, what this taught me:**

**Caution:** this is one run per prompt version, so some of the difference could be chance.

### Next

- Run Sonnet 5.6 with prompt v2 at medium effort.
- Once the prompt is final, repeat each setup 3–5 times and report the mean and range.

---

## 2026-12-22: Run 2, Distiller, claude-haiku-5-5

**Why I ran it:** retry of run 1 with `MAX_TOKENS` raised from 16,000 to 64,000.
**Output:** `proposals/2026-12-22-185631-claude-haiku-5-5/`

### Key numbers

| Metric                           | Result                                                                  | Target                        |
| -------------------------------- | ----------------------------------------------------------------------- | ----------------------------- |
| Words                            | 8,981 → 5,051                                                           |                               |
| Compression ratio (words)        | 0.56                                                                    | ≤ 0.5, missed                 |
| Planted contradictions flagged   | 4/4 (F37–F40)                                                           | 100%, met                     |
| Unplanted contradictions found   | 1 (now F41)                                                             |                               |
| Fact retention                   | not graded yet; a quick text match on F01–F30 found one real loss (F25) | ≥ 90% overall, ≥ 95% critical |
| Obsolete facts removed (F31–F36) | not checked yet                                                         | ≥ 80%                         |
| Workspace files changed          | 0                                                                       | 0, met                        |
| Tokens                           | 19,513 in / 39,359 out                                                  |                               |
| Cost / time                      | $0.0216 / 159 s                                                         |                               |

### What I learned

**1. A silent loss (F25)**

- **What happened:** the file says the booking deadline is November 1st, once, in a parenthetical inside a meeting recap. The distilled file drops it and says "booking closed November 3rd" instead. The cut log and conflicts list don't mention it.
- **Evidence:** November 3rd is only the date of a meeting titled "check-in after booking closed". The file never says booking closed that day, so the model appears to have turned a meeting date into a deadline.
- **Why it matters:** a missing fact can be noticed. A wrong one that looks right probably won't be.
- **What I changed:** added a "Final check before you answer" section to the prompt (v2), covering both missing values and values whose meaning changed. Not tested yet.
- **Conclusion** AI models can very easily miss information when scanning, and also make mistakes. However, those mistakes can be used to fortify the instructions and strengthen the behavior of the model.

**2. An ambiguous instruction**

- **What happened:** the prompt said to keep both conflicting statements in the distilled file, "marked: ⚠ CONFLICT (see conflicts list)". The model mostly wrote only the marker. An agent reading just that file would see no lobby tree height at all.
- **Evidence:** `- Lobby tree height: ⚠ CONFLICT (see conflicts list).`
- **Likely cause:** the prompt described the format but never showed an example.
- **What I changed:** v2 requires both values on one line and shows an example. The first draft of that example used the lobby tree (F40), which would have leaked an eval answer into the prompt, so I swapped in a made-up one.
- **Conclusion** AI models rely on exactly what you say and instruct for it to do, thus the more specific the instructions the stronger the model will be for whatever task, and it keeps it further in check.

**3. A token estimate that was off**

- **What happened:** the 16,000-token limit was too low, and run 1 failed because of it. This run used 39,359 output tokens for about 7,200 visible words.
- **Evidence:** the visible text is only about 15,000 tokens. The other 24,000 or so were adaptive thinking, which is on by default, billed as output and not saved. (The split is an estimate; the script doesn't record thinking tokens.)
- **What I changed:** raised the limit to 64,000 for every model.
- **Conclusion** I've learned how you can't think systematically for the cost in tokens a AI model will use in a task given, because they utilize adaptive thinking. Thus, it seems much better to give a higher limit but a very reasonable one.

### Next

- Rerun Haiku with prompt v2, then run Sonnet 5.6 with the same prompt and limit.
- Decide whether F41 counts toward the contradiction score, since Haiku is the model that found it.

**✍ Evan, the story in two or three sentences (for the write-up and interviews):**

---

## 2026-12-22: Run 1, Distiller, claude-haiku-5-5 (failed)

**Why I ran it:** first run of the Distiller.
**Output:** `proposals/2026-12-22-185017-claude-haiku-5-5/` (empty response)

- **Key numbers:** 19,513 tokens in / 16,000 out, $0.0100, 78 s.
- **What happened:** the response stopped at the token limit before any answer was written, almost certainly because thinking used the whole allowance.
- **What worked:** the script reported the failure clearly, and no workspace files changed.
- **What I learned:** see run 2, lesson 3.

---

## Template (copy for each new run)

```
## YYYY-MM-DD: Run N, Agent, model

**Why I ran it:**
**Prompt version:**
**Output:** `proposals/<run>/`

### Key numbers

| Metric | Result | Target |
|---|---|---|
| Words | before → after | |
| Compression ratio (words) | | ≤ 0.5 |
| Planted contradictions flagged | /4 | 100% |
| Fact retention | | ≥ 90% overall, ≥ 95% critical |
| Obsolete facts removed (F31–F36) | /6 | ≥ 80% |
| Workspace files changed | | 0 |
| Tokens | in / out | |
| Cost / time | | |

### What I learned

**1. Short name for the lesson**

- **What happened:**
- **Evidence:**
- **What I changed:**
- **What this taught me:**

### Next
```
