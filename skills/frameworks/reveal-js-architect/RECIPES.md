# Reveal.js Architect - Recipes

Reference implementations. Load on demand when the user actually needs a skeleton.

## Vanilla project skeleton

```
deck/
├── index.html          # shell: reveal.js CSS/JS links, plugin scripts, <div class="reveal">
├── slides.md           # data-markdown source (if Markdown-mode)
├── css/
│   └── custom.css       # theme override, loaded after the built-in theme
├── js/
│   └── main.js           # Reveal.initialize({...}), plugin registration
├── assets/
│   └── images/, media/
└── package.json          # if using npm + Vite instead of CDN links
```

`index.html` shell (CDN form):

```html
<!doctype html>
<html>
<head>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/reset.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/reveal.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/theme/black.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/plugin/highlight/monokai.css">
  <link rel="stylesheet" href="css/custom.css">
</head>
<body>
  <div class="reveal"><div class="slides">
    <!-- External slides.md requires an HTTP server (browsers block fetch over file://).
         For direct file:// viewing, inline Markdown with <section data-markdown><textarea data-template>...</textarea></section>. -->
    <section data-markdown="slides.md" data-separator="^\n---\n$" data-separator-vertical="^\n--\n$"></section>
  </div></div>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/reveal.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/plugin/markdown.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/plugin/notes.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@6.0.1/dist/plugin/highlight.js"></script>
  <script src="js/main.js"></script>
</body>
</html>
```

`js/main.js`:

```js
Reveal.initialize({
  hash: true,
  controls: true,
  progress: true,
  center: true,
  transition: 'slide',
  plugins: [ RevealMarkdown, RevealHighlight, RevealNotes ],
});
```

**Fixed-height slide canvas** (full-bleed background, or a scrollable body panel) - `<section>` never has a set height, so an inner wrapper must use a px height matching `Reveal.initialize`'s `height`, not `%`:

```css
:root { --slide-height: 720px; } /* keep in sync with Reveal.initialize({ height: 720 }) */

.slide-inner {
  height: var(--slide-height); /* not 100% - <section> has no set height to inherit */
  display: flex;
  flex-direction: column;
}

.slide-body {
  flex: 1;
  overflow-y: auto; /* now has a real box to scroll within */
}
```

npm + Vite project instead (`js/main.js` as the Vite entry, referenced from `index.html` with `<script type="module" src="/js/main.js"></script>`):

```js
import Reveal from 'reveal.js';
import 'reveal.js/reset.css';
import 'reveal.js/reveal.css';
import 'reveal.js/theme/black.css';
import 'reveal.js/plugin/highlight/monokai.css';

import Markdown from 'reveal.js/plugin/markdown';
import Highlight from 'reveal.js/plugin/highlight';
import Notes from 'reveal.js/plugin/notes';

Reveal.initialize({
  hash: true,
  controls: true,
  progress: true,
  center: true,
  transition: 'slide',
  plugins: [ Markdown, Highlight, Notes ],
});
```

**The 6.0.1 package `exports` map has no `dist/` prefix and no `.esm.js` suffix** on these subpaths - `reveal.js/dist/reveal.css` and `reveal.js/plugin/notes/notes.esm.js` both 404 under npm/Vite (while the CDN build above loads `dist/plugin/<name>.js` and `dist/plugin/highlight/monokai.css`). Verify with `npm view reveal.js@6.0.1 exports` before assuming a path.

## React project skeleton

```
src/
├── App.tsx              # <Deck> root, plugin/config props
├── slides/
│   ├── IntroSlide.tsx     # one component per <Slide>
│   ├── DataSlide.tsx      # example: slide fed by live app state
│   └── index.ts
└── styles/
    └── custom.css
```

`App.tsx`:

```tsx
import { Deck, Slide, Stack, Fragment } from '@revealjs/react';
import 'reveal.js/reset.css';
import 'reveal.js/reveal.css';
import 'reveal.js/theme/black.css';
import RevealHighlight from 'reveal.js/plugin/highlight';
import 'reveal.js/plugin/highlight/monokai.css';
import RevealNotes from 'reveal.js/plugin/notes';

export function App() {
  return (
    <Deck
      plugins={[RevealHighlight, RevealNotes]}
      config={{ hash: true, transition: 'slide' }}
    >
      <Slide>
        <h1>Title</h1>
        <Fragment as="p">Revealed second</Fragment>
      </Slide>
      <Stack>
        <Slide><h2>Sub-slide 1</h2></Slide>
        <Slide><h2>Sub-slide 2</h2></Slide>
      </Stack>
    </Deck>
  );
}
```

Use `<Stack>` around `<Slide>` children for vertical slides, and `as="p"` / `as="div"` or `asChild` on `<Fragment>` whenever wrapping block elements (`<Fragment>` renders a `<span>` by default). Check `@revealjs/react`'s current API surface before production use (0.2.x is pre-1.0 and props may still shift).
