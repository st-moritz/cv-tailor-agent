---
name: cv-tailor
description: Tailor a one-page WSO-format CV and a notes PDF from all past CVs. Use when the user pastes, links or attaches a job posting and asks for a CV, resume or application for it.
---
# CV tailor

Produce a one-page CV and a separate notes PDF in the project's `output/`. Follow the headings in order, reading each linked file when you reach it. Links are relative to this skill.

## [Locations](implementation/locations.md) and [priorities](implementation/priorities.md)

Set up the paths and read the project rules if present. Prefer source material. Never invent names, contact details, university, degree, GPA, employers, dates or certifications. List every unsourced claim under "Invented" and conflicts under "To confirm".

## 1. [Get the posting](implementation/posting.md)

Use the actual posting and match its language. Ask for missing inputs.

## 2. [Read the guide](references/cv-writing-guide.md)

Read the full guide before drafting. Use a single column, no profile, summary, photo, icons or colour, and at least 10pt body text.

## 3. [Analyse all past CVs](implementation/sources.md)

Read the entire source bank and inspect the closest matches in full. Never change existing sources or prior outputs.

## 4. [Analyse the posting and map it](implementation/mapping.md)

Map the requirements and top keywords to the evidence.

## 5. [Write the CV as JSON](implementation/cv-json.md)

Keep the main CV's structure and prioritise the most relevant material.

## 6. [Build the CV](implementation/build.md)

Generate both PDFs, resolve warnings and check the page fit.

## 7. [Check it](implementation/check.md)

Inspect the preview, verify the content against the sources and rebuild if needed.

## 8. [Report](implementation/report.md)

Return both PDF paths, source coverage, layout, key decisions and all items requiring disclosure or confirmation.
