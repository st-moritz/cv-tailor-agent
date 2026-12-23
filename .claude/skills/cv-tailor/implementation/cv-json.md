# Write the CV as JSON

Keep the main CV's structure: Education → Experience → Activities & Leadership → Skills. **Never add a summary, profile or objective.** Save it as `$WORK/cv.json`:

```json
{
  "name": "Jane Doe",
  "contact": ["District, City", "0000-000-00-00", "jane@example.com",
              {"text": "LinkedIn", "url": "https://www.linkedin.com/in/jane-doe/"}],
  "sections": [
    {"title": "Education", "entries": [
      {"org": "Example University", "location": "City",
       "role": "B.S. in Economics, GPA: 3.40/4.00", "dates": "Oct 2023 – Jun 2027",
       "lines": [{"label": "Relevant Coursework", "text": "Financial Accounting, Corporate Finance, ..."}]}]},
    {"title": "Experience", "entries": [
      {"org": "Example Bank – Payments", "location": "City",
       "role": "Operations Intern", "dates": "Apr 2026 – Present",
       "bullets": ["Process 80+ cross-border payment instructions weekly ..."]}]},
    {"title": "Activities & Leadership", "entries": [{"org": "Example Club", "role": "Member"}]},
    {"title": "Skills", "lines": [{"label": "Technical", "text": "..."},
                                  {"label": "Certifications", "text": "..."},
                                  {"label": "Languages", "text": "..."}]}
  ]
}
```
Copy contact details, dates and GPA from the sources. The layout (bold org, italic role and dates, right-aligned location and dates, rules under headings) comes from the script. Don't put formatting marks in the text.

- **Bullets:** The [CV Writing guide](../references/cv-writing-guide.md) must be taken into account for this part.
- **Coursework:** 4–6 courses, the most relevant first. Prefer sourced courses. Invented courses must be plausible for the degree and university in the main CV.
- **Skills:** hard skills only, grouped (Technical, a domain group such as Accounting & Finance, Certifications, Languages). Put the posting's skills first (sourced or invented). Drop or push back what's irrelevant.
