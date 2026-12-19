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

**Bullets:**
- Follow the guide's anatomy: **action verb + tool + metric + impact**, and show soft skills through actions ("with 6+ stakeholders", "for senior analysts"), never as adjectives.
- **Tense:** present tense for the current role (dates ending in "Present"), past tense for every earlier role. No -ing openers.
- **Order:** within each role, the bullet that best matches the posting comes first. Give the most relevant role the most bullets (usually 4 for the current role, 3 for the previous one, 1 for each activity).
- **Keywords:** use the posting's exact terms, and use each one once or twice at most. Readability beats keyword count.
- **Length:** aim for at most two lines per bullet. Cut filler ("in order to", "successfully", "various"), stacked adjectives and anything that sounds like generated copy. It should read like a sharp person wrote it: factual, specific, confident.
- **Numbers:** prefer numbers from the source CVs. Invented numbers are allowed if they're realistic for the role and the timeframe. List them under "Invented".

**Coursework:** 4–6 courses, the most relevant first. Prefer sourced courses. Invented courses must be plausible for the degree and university in the main CV.

**Skills:** hard skills only, grouped (Technical, a domain group such as Accounting & Finance, Certifications, Languages). Put the posting's skills first (sourced or invented). Drop or push back what's irrelevant.
