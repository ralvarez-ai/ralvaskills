# Hugo Recipes

Reference implementations referenced from [SKILL.md](SKILL.md). Loaded on demand.

## Project tree

```text
my-site/
├── hugo.toml                 # site config (TOML)
├── go.mod                    # Hugo Modules manifest
├── archetypes/
│   └── posts.md              # front-matter template for `hugo new posts/foo.md`
├── content/
│   ├── _index.md             # home page content
│   └── posts/
│       └── launch-day/
│           ├── index.md      # leaf Page Bundle
│           └── cover.jpg
├── layouts/
│   ├── baseof.html
│   ├── home.html
│   ├── page.html
│   ├── list.html
│   ├── _partials/
│   │   ├── head.html
│   │   └── footer.html
│   ├── _shortcodes/
│   │   └── figure.html
│   └── _markup/
│       ├── render-image.html
│       └── render-link.html
├── assets/
│   ├── css/app.scss
│   └── js/app.ts
├── static/
│   ├── favicon.ico
│   └── robots.txt
├── data/
│   └── authors.yaml
├── i18n/
│   ├── en.toml
│   └── es.toml
└── public/                   # build output (gitignored)
```

## Template hierarchy

`baseof.html` - the single shell:

```html
<!doctype html>
<html lang="{{ site.Language.Lang }}">
  <head>{{ partial "head.html" . }}</head>
  <body>
    {{ block "main" . }}{{ end }}
    {{ partial "footer.html" . }}
  </body>
</html>
```

`page.html` extends it:

```html
{{ define "main" }}
  <article>
    <h1>{{ .Title }}</h1>
    {{ .Content }}
  </article>
{{ end }}
```

## Hugo Module setup

```toml
# hugo.toml
[module]
  [[module.imports]]
    path = "github.com/example/hugo-theme-foo"
  [[module.imports.mounts]]
    source = "layouts/_partials/footer.html"
    target = "layouts/_partials/footer.html"   # override theme partial
```

```bash
hugo mod init github.com/me/my-site
hugo mod get github.com/example/hugo-theme-foo@v1.4.0
hugo mod vendor   # commit _vendor/ for reproducible builds
```

## Asset pipeline chain

```html
{{ $css := resources.Get "css/app.scss"
  | css.Sass (dict "transpiler" "dartsass" "outputStyle" "compressed" "enableSourceMap" false)
  | css.PostCSS
  | minify
  | fingerprint }}
<link rel="stylesheet" href="{{ $css.Permalink }}"
      integrity="{{ $css.Data.Integrity }}" crossorigin="anonymous">
```

Requires the external `sass` binary (Dart Sass) on `PATH` and `postcss`/`postcss-cli` when calling `css.PostCSS`.

## Render hook examples

`layouts/_markup/render-image.html` - resolve Page Bundle / `assets/` images with dimensions and lazy loading:

```html
{{- $dest := .Destination -}}
{{- $u := urls.Parse $dest -}}
{{- $img := "" -}}
{{- if not $u.IsAbs -}}
  {{- $img = .Page.Resources.Get $dest -}}
  {{- if not $img -}}
    {{- $img = resources.Get (strings.TrimPrefix "/" $dest) -}}
  {{- end -}}
{{- end -}}
{{- with $img -}}
  <img src="{{ .RelPermalink }}"
       {{- if and .Width .Height }} width="{{ .Width }}" height="{{ .Height }}"{{ end }}
       alt="{{ $.Text }}"
       {{- with $.Title }} title="{{ . }}"{{ end }}
       loading="lazy" decoding="async">
{{- else -}}
  <img src="{{ $dest | safeURL }}" alt="{{ .Text }}"
       {{- with .Title }} title="{{ . }}"{{ end }}
       loading="lazy" decoding="async">
{{- end -}}
```

`layouts/_markup/render-link.html` - open external links in a new tab:

```html
{{- $u := urls.Parse .Destination -}}
<a href="{{ .Destination | safeURL }}"
   {{- if $u.IsAbs }} target="_blank" rel="noopener noreferrer"{{ end }}>
  {{ .Text | safeHTML }}
</a>
```

## GitHub Pages deploy workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy Hugo
on:
  push:
    branches: [main]
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
        with: { fetch-depth: 0 }
      - id: pages
        uses: actions/configure-pages@v5
      - uses: actions/setup-go@v5
        with: { go-version-file: go.mod } # needed only for non-vendored Hugo Modules
      # Pin third-party actions to a full commit SHA per ci-cd-architect §4.
      - uses: peaceiris/actions-hugo@<40-char-sha> # v3.0.0
        with: { hugo-version: '0.161.1', extended: true }
      # Install external Dart Sass (`sass`) on PATH when using css.Sass with transpiler "dartsass".
      - run: hugo --minify --baseURL "${{ steps.pages.outputs.base_url }}/"
      - uses: actions/upload-pages-artifact@v3
        with: { path: ./public }
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
```

## Cache layers reference

| Layer | Location / API | Behavior & CI notes |
|---|---|---|
| File cache | `[caches]` (`$HUGO_CACHEDIR`) | Persists `resources.GetRemote` responses, images, and processed assets across builds. |
| Image / asset gen | `resources/_gen/` | Stores processed images and transpiled CSS outputs; useful when CI lacks external `sass` or heavy transforms (otherwise regenerate hermetically). |
| Hugo Modules cache | Go module cache + `_vendor/` | Commit `_vendor/` (`hugo mod vendor`) for offline/reproducible builds without `setup-go` downloads. |
| Template cache | `partialCached` | Memoizes expensive partials per cache key; pass every varying input in the key args or stale data bleeds across pages. |
