# Build the CV

```bash
python3 "$SKILL_DIR/scripts/build_pdf.py" cv "$WORK/cv.json" \
  "$PROJECT_DIR/output/${NAME}_COMPANY_ROLE.pdf"
```
- The script picks the largest body size between 11 and 10pt that fits on one page. It then prints the size, how full the page is, the PDF path and a PNG preview path.
- **Exit code 2 = overflow.** Cut the lowest-value content (weakest bullet, least relevant course or skill, activity detail) and rebuild. Don't shrink the font or margins.
- **Fill below ~85%** leaves visible empty space. Add back the next most relevant bullet or course.
- **WARNING lines** (weak and -ing openers) must be fixed.
- **NOTE lines** flag numbers that are in no source CV or in only one. That's fine when intended. Make sure every invented number is listed under "Invented", and fix any that are just typos.
- If the name already exists, the script refuses to overwrite it, because earlier CVs are the source bank. Pick a more specific name. Use `--replace` only on a file this same run created.

Then write `$WORK/notes.json` and build the notes (minimal):
```json
{"role": "Audit Intern", "company": "EY", "date": "2026-12-14",
 "sources": "Built from all 27 past CVs; closest: ...",
 "decisions": ["..."], "alignment": ["..."], "keywords": ["..."],
 "invented": ["..."], "to_confirm": ["..."]}
```
```bash
python3 "$SKILL_DIR/scripts/build_pdf.py" notes "$WORK/notes.json" \
  "$PROJECT_DIR/output/${NAME}_COMPANY_ROLE_notes.pdf"
```
