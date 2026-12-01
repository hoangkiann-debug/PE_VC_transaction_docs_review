# Comment-Only Review Mode

Use for first-pass review unless the user expressly asks for redline.

## Principles

- Do not alter original contract text.
- Anchor each comment to a unique verbatim excerpt from the current visible
  `.docx` text. A paraphrase, clause summary, or repeated generic phrase is not
  a valid native-comment anchor.
- Keep comments lawyer-ready: concise issue, risk, proposed wording, fallback.
- Write every comment in the primary transaction-document language: Chinese for Chinese agreements, English for English agreements by default.
- Before creating native comments, obtain the author display name from the user's current instruction or an authorized preference profile. If it is absent, ask the user; never default to `Codex`, `AI`, `Agent`, or `Reviewer`.
- Insert native Word comments only into a separate output file with
  `scripts/apply_comment_plan.py apply`; never modify the source in place.
- If native comments cannot be inserted during the current run, produce a
  comment plan table and state that insertion and DOCX verification remain
  pending.
- For major negotiation points, also add or update the Major Issue List so the same point can be tracked across later drafts.

## Comment Fields

Each comment should contain:

```text
Issue:
Our position:
Market context:
Legal basis: [omit if purely commercial/non-legal]
Authority / verification status: [required if legal]
Proposed revised wording:
Fallback:
Question for client/counterparty: [if needed]
```

## Risk Labels

- High: legal invalidity/enforcement obstacle, economics materially adverse, governance deadlock, uncapped founder liability, missing core investor protection.
- Medium: negotiable market deviation, ambiguity, incomplete procedure, unfavorable but not fatal position.
- Low: drafting clarity, cross-reference, consistency, formatting, or optional cleanup.

## Comment Plan CSV Columns

Use these columns when preparing comments without inserting them into Word:

Use `assets/comment-plan-template.csv` for English output and
`assets/comment-plan-template-zh.csv` for Chinese output. Keep the nine semantic
columns stable so `scripts/make_comment_plan.py` can generate either language.
Before applying the plan, confirm that every `Anchor Text` / `锚定文本` value
occurs exactly once in the visible main-document text. `apply_comment_plan.py`
fails atomically on a missing or ambiguous anchor by default.

## Native Word Comment Workflow

1. Confirm the exact Word comment display name. Initials may be supplied by the user or derived from that name.
2. Generate and validate the comment-plan CSV.
3. Apply comments to a new file and save the JSON apply report:

   ```bash
   python3 scripts/apply_comment_plan.py apply source.docx comments.csv \
     --output reviewed-comments.docx --report reviewed-comments.apply.json \
     --author "用户确认的显示名称"
   ```

4. Require the report to show the confirmed author and initials, an unchanged
   visible-text hash, all requested comments inserted, valid comment
   relationships/content types, and no missing or ambiguous anchors.
5. Render both source and reviewed files and inspect every page. A native comment
   must not alter visible agreement text or page layout.
6. Keep the source and apply report. To reverse the operation, run the `rollback`
   subcommand with that report; rollback removes only the inserted comment IDs.

Current insertion scope is the main document story and the anchor is the whole
matched paragraph. Header, footer, footnote, endnote, text-box, and exact
substring-range comments require manual Word tooling or a future extension.

## Redline Transition

Only after user approval:

- Confirm the display name for the tracked revisions if it is not already explicit; do not inherit a tool or model name (`Codex`, `AI`, `Agent`, `Reviewer`, etc.).
- Convert accepted proposed wording into deterministic OOXML Track Changes in a separate file using `scripts/apply_redline_plan.py`:

  ```bash
  python3 scripts/apply_redline_plan.py apply source.docx redlines.csv \
    --output reviewed-redline.docx --report reviewed-redline.apply.json \
    --author "用户确认的显示名称"
  ```

- Verify in the apply report that `source_file_unchanged`, `before_text_matches_source`, and `revision_identity_ok` are all `true`. Use `apply_redline_plan.py rollback` with that report if any revision batch must be reversed cleanly.
- Preserve the issue log for negotiation context.
- For multi-option wording, ask the user which version to use or choose the balanced version and explain.

## Later-Round Comments

When reviewing counterparty Track Changes:

- Anchor comments to the changed text, not only the original clause.
- State whether the change accepts, partially accepts, rejects, or reopens our prior position.
- For any tracked major issue, include the Major Issue ID in the comment text when feasible.
- Do not re-argue closed points unless the new draft changes the deal economics, control position, enforceability, or cross-document consistency.
