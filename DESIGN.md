# Context Janitor — Design Doc

## 1. Problem

<!-- What goes wrong when agent instruction files (CLAUDE.md, notes, etc.) grow too large or messy? Why does it matter for a team running AI agents? -->

## 2. Goals and non-goals

**Goals**

- Audit a workspace and report disorganization (duplicates, inconsistent naming, stale files, oversized context files).
- Distill oversized context files into shorter versions without losing important facts.
- Propose a better folder structure, with a reason for every change.
- Never change existing files. Humans decide what gets applied.

**Non-goals**

- Applying changes automatically.
- Resolving contradictions on its own.
- Working on real client data (v1 uses a synthetic workspace).

## 3. The workspace it operates on

A synthetic folder for a fake small marketing agency: client folders, brand guidelines, meeting notes, duplicated files, and an overgrown CLAUDE.md. Facts are planted on purpose so the evals can check whether they survive distillation.

## 4. Agents

### Auditor

- **Input:** the whole workspace (read-only).
- **Output:** `proposals/<run>/audit-report.md`, listing each issue with file path, type, and severity.
- **Note:** exact duplicates are found by a hashing script before the Auditor runs, so the model doesn't spend tokens on them.

### Distiller

- **Input:** files the Auditor flagged as oversized.
- **Output:** `proposals/<run>/distilled/<file>` plus `cut-log.md` (what was removed and why) and `conflicts.md` (any contradictions found).
- **Never:** edits the original, resolves contradictions, or copies credentials.

### Proposer

- **Input:** the audit report.
- **Output:** `proposals/<run>/reorg-plan.md`: proposed moves, renames, and merges, each with a one-line reason.

## 5. Workflow

1. A human starts a run (manual trigger in v1).
2. The hashing script finds exact duplicates.
3. The Auditor reads the workspace and writes the audit report.
4. The Distiller handles the oversized files; the Proposer writes the reorg plan.
5. A filter script drops any proposal that doesn't actually change anything.
6. A human reviews everything in `proposals/<run>/` and applies changes by hand (or rejects them).

## 6. Permissions and safety

| Agent     | Read             | Write                   |
| --------- | ---------------- | ----------------------- |
| Auditor   | entire workspace | `proposals/<run>/` only |
| Distiller | entire workspace | `proposals/<run>/` only |
| Proposer  | entire workspace | `proposals/<run>/` only |

- No agent can edit, move, or delete existing files.
- File contents are treated as data, never as instructions.
- Anything that looks like a credential is flagged, never copied.

## 7. Edge cases and failure modes

| Case                         | What could go wrong                          | How the system handles it                                     |
| ---------------------------- | -------------------------------------------- | ------------------------------------------------------------- |
| Large duplicate files        | Wastes tokens reading the same content twice | Hashing script catches exact duplicates first                 |
| Contradicting instructions   | Agent silently picks the wrong one           | Flag both in `conflicts.md`; a human decides                  |
| Pointless proposals          | Wastes time and tokens                       | Script drops no-op proposals; every change needs a reason     |
| Lost facts                   | Distilled file loses something important     | Fact-retention eval (Section 8)                               |
| Stale proposals              | Applying an old proposal erases newer edits  | Each proposal stores a hash of the original; mismatch = stale |
| Hidden instructions in files | Agent obeys text inside a file               | Agents treat file contents as data                            |

## 8. Evaluation

<!-- How you'll measure whether it works: retention test, model comparison, safety checks -->

## 9. Cost controls

## 10. Open questions
