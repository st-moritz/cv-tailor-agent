# cv-tailor-agent

A Claude Code project that turns a job posting and your past CVs into a one-page WSO-format CV.

## Quick start

1. From the project root, install the PDF dependencies with `python3 -m pip install pymupdf reportlab` in your Python environment.
2. Put your Markdown, PDF or DOCX files in `.claude/skills/cv-tailor/assets/past-cvs/`. The shortest filename is the main CV unless you set `CV_MAIN` to another filename.
3. Open Claude Code at the project root and run `/cv-tailor` with a posting, or ask the `cv-tailor` agent to tailor your CV. No global install or symlink is needed.

The [agent](.claude/agents/cv-tailor.md) preloads [SKILL.md](.claude/skills/cv-tailor/SKILL.md). Each heading links to instructions in `implementation/` or the [writing guide](.claude/skills/cv-tailor/references/cv-writing-guide.md). The Python scripts read all past CVs and previous CVs in `output/`, excluding notes. The new PDF goes into `output/`, and a Markdown copy goes into `.claude/skills/cv-tailor/assets/past-cvs/`.

Share the `.claude/` configuration with this README and `.gitignore`. Keep personal CVs, `output/` and optional project rules in `CLAUDE.md` local. Ignore rules do not remove files from earlier Git history.
