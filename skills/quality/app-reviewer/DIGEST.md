# app-reviewer (digest)

End-to-end audit of an existing website or web app: run it, capture, walk the flows, judge design and engineering, report.

## Always-on rules

- Propose, never edit.
- Every finding has evidence; claims about rendering come from a browser.
- Wait past transitions and retries before reading state; confirm focus claims with a screenshot.
- Check the code before reporting a bug; deliberate behaviour is not a defect.
- State what was not checked.
- The product's own design system is the first standard.
- Check every target surface against the platform matrix: size classes (sweep 320, 390, 768 and 1440 px for overflow), safe areas and insets, system back gestures, native chrome (sidebar toggles must not shift persistent header actions), touch/pointer/keyboard, font scale, dark/high contrast, reduced motion, simultaneous `503` outage handling, and Storybook/app default token parity.
- Native apps are captured from simulator, emulator or device screenshots and platform accessibility inspectors; never judged from source alone.
- When iterating, keep generation and review separate and grade each round against written criteria with evidence.

## Hard constraints

- Never submit, delete, pay or send on production during a review.
- Never report performance numbers from a development server.

Invoke the full skill when: asked to review, audit or critique a site or web app, or to explain why it feels off or slow.

Full guide: invoke the app-reviewer skill.
