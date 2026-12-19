# Locations

Run from the project root containing `.claude/`. Keep these values for subsequent commands, using the same scratch directory throughout:

```bash
PROJECT_DIR="$PWD"
SKILL_DIR="$PROJECT_DIR/.claude/skills/cv-tailor"
WORK="$(mktemp -d)"
```

- Read `$PROJECT_DIR/CLAUDE.md` once if present. The writing guide is `$SKILL_DIR/references/cv-writing-guide.md`.
- `$SKILL_DIR/scripts/` needs PyMuPDF and ReportLab in the active Python environment. Keep JSON, source extracts and previews in `$WORK`.
- Read Markdown, PDF and DOCX sources from `$SKILL_DIR/assets/past-cvs/` and `$PROJECT_DIR/output/`. Exclude `*_notes` files. If there are no CVs, ask the user to supply one.
- The shortest CV filename is the main CV unless `CV_MAIN` specifies another filename. Use it for structure and set `NAME` to its stem, e.g. `NAME=CV_Jane_Doe`. Other versions supply alternative wording and facts in English and Turkish.
- Write `${NAME}_COMPANY_ROLE.pdf` and `${NAME}_COMPANY_ROLE_notes.pdf` to `$PROJECT_DIR/output/`. Replace COMPANY and ROLE with actual names, without spaces. Drop ROLE if the company alone is specific enough. Use the same stem for both files. The script creates `output/` if missing.
