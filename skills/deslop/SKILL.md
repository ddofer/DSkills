---
name: deslop
description: Removes AI tells and stiff jargon inflation from prose (use writing-for-readers first on rough drafts). Use when asked to deslop or humanize text. For UIs, HTML pages, slides or graphics use visual-deslop.
argument-hint: "<file or text>"
---

These habits mark text as machine-written. Most of them do not make it harder to read, so make the text clear first with `writing-for-readers` (if installed). That pass already removes "not X, but Y", significance bolted onto a fact, chat leftovers, em dashes, stacked hedges, vague nouns, project jargon, overloaded ordinary words, compressed syntax and a new word for the same thing. Never trade clarity for a tell.

Then read the piece aloud in your head, aiming for spare, concrete prose (Hemingway over corporate polish) fitted to the reader's domain. The test for each sentence: would a blunt, fluent colleague in this field write it this way? Treat the cues below as suggestions, not a rigid ban list; keep anything that clearly works better as written.

## Strong tells (usually worth cutting)

- **Words that spiked with LLMs:** delve, tapestry, testament, realm, pivotal, intricate, meticulous, multifaceted, underscore, showcase, foster, bolster, garner, seamless, vibrant, transformative; "landscape" and "navigate" used as figures of speech.
- **Jargon inflation:** replacing plain words with stiff academic or corporate substitutes ("remained invariant" for "did not change", "exhibited elevated" for "had higher", "utilize", "facilitate", "operationalize", or "framework", "paradigm", "methodology" for a small script or step). Judge by audience: keep exact technical terms the reader uses, and never flatten precision into vague or wordy paraphrases.
- **Stock openers and closers:** "In today's fast-paced world", "In the ever-evolving landscape of", "At its core", "When it comes to", "In conclusion", "Ultimately", "The journey doesn't end here".
- **Hooks:** "But here's the kicker", "Here's the thing", "Let's dive in", "Let that sink in".
- **A last line shaped like a quotation:** "In the end, the question isn't what the model can do. It's what we do with it."
- **Decoration:** emoji on headings or bullets, Unicode bold, mechanical title-case headings (use sentence case unless the venue requires title case).
- **Sources that can't be found:** a citation, quote or "experts say" with nothing behind it. This one is also an error; check every reference.

## Weak tells (edit when several stack up)

- Threes everywhere: three adjectives, three phrases, three bullets of equal length.
- Every sentence 15 to 25 words and every paragraph the same size. Let length follow content: a short sentence for a short point.
- A bold lead and a colon on every bullet; headings on a short text; a summary after each section.
- Bullets where a paragraph would carry the reasoning.
- Balance as a reflex: "while X, Y", "both have merits", "the truth lies in between".
- Curly quotes where the surrounding text uses straight ones; no contractions in an informal piece.
- In fiction and poetry: weather that mirrors feelings, characters who all talk alike, and the stock mood words (whisper, echo, ache, ember).

## How

- When asked to review, show a short before/after table of the worst cases. When asked to edit, edit, then check that no number, citation or reference was lost.
- For a quick automated sweep on `.md`, `.tex`, `.rst` or `.txt`, run `python3 <writing-for-readers folder>/scripts/prose_lint.py <file> [--em-dash]` (if installed).
- If running standalone without `writing-for-readers`, also run a contextual jargon pass alongside the tells: cut insider nicknames, undefined acronyms and stiff substitutes that obscure meaning for this reader, while keeping standard domain terms the audience expects. When a bad label comes from code, tables or templates, fix it at the source (see `writing-for-readers/references/editing-pass.md` if installed).
- Don't trade one habit for another. If every cut clause becomes ", because…", that is the new tell.
- Don't add typos, slang or forced quirks to seem human. What shows a person wrote it is the particular: the real name, the date, the number, the example, and an opinion stated outright.
- Don't promise that the text will pass a detector. Detectors misfire on clear, careful writing.
- For AI tells in UIs, slides or graphics, use `visual-deslop`.
