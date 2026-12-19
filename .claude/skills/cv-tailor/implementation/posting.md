# Get the posting

The user pastes it, links it or attaches it. Fetch a URL with WebFetch, or with agent-reach for LinkedIn and similar sites. Convert a PDF or DOCX with `markitdown`. If there's no posting or it can't be retrieved, ask the user to paste the text. Don't tailor to a guessed job description.

Note the posting's **language**. Write the CV in that language: English by default, Turkish for a Turkish posting (past Turkish CVs are examples to borrow wording from). Use proper Turkish characters (İ, ş, ğ, ç, ö, ü) and translated section names (Eğitim, Deneyim, …), and set `"lang": "tr"` in the CV JSON so the headings uppercase correctly (EĞİTİM, not EĞITIM).
