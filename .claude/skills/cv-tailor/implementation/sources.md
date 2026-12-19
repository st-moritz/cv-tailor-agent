# Analyse all past CVs

```bash
python3 "$SKILL_DIR/scripts/sources.py" > "$WORK/bank.md"
python3 "$SKILL_DIR/scripts/sources.py" --raw > "$WORK/sources.txt"
```
`bank.md` is the analysis of every CV in the folder, and it grows with each new CV. **Read all of it.**
- **The file list** at the top has one line per CV with its date (frontmatter `date:`), language and how many entries and bullets were parsed. Check that the count matches the CVs in `$SKILL_DIR/assets/past-cvs/` and `$PROJECT_DIR/output/` (excluding `_notes` files, exact duplicates and `.docx` files with a same-named `.md` or `.pdf`). For any file marked `PARSE PROBLEM`, read its section in `sources.txt` instead, so no CV is skipped.
- **Facts that differ between versions** lists GPA, titles and dates side by side with counts, plus single-source numbers. Use the value from the newest file for a conflict, and list the conflict under "To confirm". Don't resolve it silently.
- **Per employer**, it lists every distinct bullet wording ever used, tagged with the CVs that used it. This is the menu for step 5. Wording used in several CVs has been sent out more than once; a CV written for a similar posting is the best starting point.
- **Coursework and skills** list every item with how many CVs use it, and whether the main CV has it.

Then pick the **2–3 past CVs closest to this posting** (same function or industry, e.g. the EY and Decathlon CVs for an audit or accounting role) and read them in full in `sources.txt`, to see how that emphasis was handled before.

**Evidence tiers.** Past CVs were themselves tailored, so some items appear in only one of them. Those may have been stretched for that one posting (e.g. a course, a tool or a number that only one CV mentions).
- **Established** (in the main CV, or in 2+ CVs): use freely.
- **Single-source** (in exactly 1 CV, not the main one): use it freely when it helps this posting.
- **Invented** (in no CV) allowed
