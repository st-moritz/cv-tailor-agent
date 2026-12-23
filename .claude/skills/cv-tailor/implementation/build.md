# Build the CV

```bash
python3 "$SKILL_DIR/scripts/build_pdf.py" cv "$WORK/cv.json" \
  "$PROJECT_DIR/output/${NAME}_COMPANY_ROLE.pdf" \
  --md "$SKILL_DIR/assets/past-cvs/${NAME}_COMPANY_ROLE.md"
```
- `--md` also saves a Markdown copy of the CV to the source bank.
- The script picks the largest body size between 11 and 10pt that fits on one page. It then prints the size, how full the page is, the PDF path and a PNG preview path.
- **Exit code 2 = overflow.** Cut the lowest-value content (weakest bullet, least relevant course or skill, activity detail) and rebuild. Don't shrink the font or margins.
- **Fill below ~85%** leaves visible empty space. Add back the next most relevant bullet or course.
- **WARNING lines** (weak and -ing openers) must be fixed.
- If the name already exists, the script refuses to overwrite it, because earlier CVs are the source bank. Pick a more specific name. Use `--replace` only on a file this same run created.