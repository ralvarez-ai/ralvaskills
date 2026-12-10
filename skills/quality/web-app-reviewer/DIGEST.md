# web-app-reviewer (digest)

End-to-end audit of an existing website or web app: run it, capture, walk the flows, judge design and engineering, report.

## Always-on rules

- Propose, never edit.
- Every finding has evidence; claims about rendering come from a browser.
- Wait past transitions and retries before reading state; confirm focus claims with a screenshot.
- Check the code before reporting a bug; deliberate behaviour is not a defect.
- State what was not checked.
- The product's own design system is the first standard.

## Hard constraints

- Never submit, delete, pay or send on production during a review.
- Never report performance numbers from a development server.

Invoke the full skill when: asked to review, audit or critique a site or web app, or to explain why it feels off or slow.

Full guide: invoke the web-app-reviewer skill.
