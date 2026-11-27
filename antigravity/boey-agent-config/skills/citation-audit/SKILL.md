---
name: citation-audit
description: Check every in-text citation in a graded or external document against the source text before it is submitted. Use before submitting a report, essay, proposal or slides that cite sources, or when the user asks to check citations.
---

1. List every in-text citation: the exact sentence, the source, and the page, slide or
   section given. Mark citations to the grader's or recipient's own material (their
   slides, readings, remarks) as high-risk.
2. Locate each source file. If a source isn't available locally, mark it "source not
   available" rather than judging it from memory or an abstract.
3. Brief an independent subagent (`research` or `self` on `pro`) that did not write the
   document (split by source if there are many). Tell it to return one row per
   citation: claim, verbatim quote, page or slide, verdict, and anything it couldn't
   check. For each citation it must:
   - find the passage that supports the claim and quote it word for word, with the
     page or slide number;
   - view slides and image-only PDF pages directly, since text extraction misses them;
   - give a verdict: supported, partly supported (say what's missing), or not supported;
   - flag claims that combine separate points from the source, and quotes the source
     itself borrows from another author (should be cited "as cited in").
   Tell it to report coverage: which sources and pages it actually viewed.
4. Check the subagent's quotes for every high-risk citation yourself against the source.
5. For anything not fully supported, propose a fix: correct the page, cite the
   original author, or narrow, replace, or remove the claim. Keep it as the team's own
   inference only when its premises are supported and cited. Don't apply fixes to a
   document the user hasn't asked you to edit.
6. Give the user a table: claim, source and location, quote, verdict, fix. Put
   high-risk and unsupported rows first, and ask them to read the quote column for the
   high-risk rows before submitting. Label the result "claim matched to quote" only for
   rows the subagent quoted and you checked.
