# ML Paper Format - Reference Implementations

Skeletons referenced from [SKILL.md](SKILL.md). General LaTeX skeletons (project tree, `.latexmkrc`, CI) live in [latex-architect/RECIPES.md](../../languages/latex-architect/RECIPES.md) and are not repeated here.

## 1. Root file per venue

Root structure differs across venues in title/author macros, column layout, final/submission toggles, and `.bst` files. Download the `.sty` and `.bst` from the official source - see [assets/VENUE_TEMPLATES.md](assets/VENUE_TEMPLATES.md).

**NeurIPS.** One option controls all three modes; the default (no option) is anonymous submission:

```latex
\documentclass{article}

\usepackage{neurips_2026}              % submission: anonymous
% \usepackage[final]{neurips_2026}     % camera-ready: de-anonymized
% \usepackage[preprint]{neurips_2026}  % arXiv preprint

\usepackage[T1]{fontenc}
\usepackage{microtype}
\usepackage{amsmath, amssymb, mathtools}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{hyperref}
\usepackage[capitalise,noabbrev]{cleveref}   % after hyperref

\title{Title}
\author{%
  Anonymous Author\\
  Anonymous Institution\\
  \texttt{anon@example.com}
}

\begin{document}
\maketitle
\input{sections/abstract}
\input{sections/introduction}
% ...
\bibliographystyle{plainnat}           % or venue .bst if shipped in the kit
\bibliography{refs}
\appendix
\input{sections/appendix}
\end{document}
```

**ICML.** Uses a two-column title block (`\twocolumn[\icmltitle{...}\begin{icmlauthorlist}...\end{icmlauthorlist}\vskip 0.3in]`), `\printAffiliationsAndNotice{}`, and `icml2026.bst` (not `plainnat`). Submission is default; `[preprint]` and `[accepted]` are package options:

```latex
\usepackage{icml2026}              % submission: anonymous
% \usepackage[preprint]{icml2026}  % arXiv preprint (non-anonymous)
% \usepackage[accepted]{icml2026}  % camera-ready
\icmltitlerunning{Short Title}
% Inside document:
\twocolumn[
  \icmltitle{Title}
  \begin{icmlauthorlist}
    \icmlauthor{Author Name}{inst}
  \end{icmlauthorlist}
  \icmlaffiliation{inst}{Institution}
  \icmlcorrespondingauthor{Author Name}{email@example.com}
  \vskip 0.3in
]
\printAffiliationsAndNotice{}
% Bibliography:
\bibliographystyle{icml2026}
\bibliography{refs}
```

**ICLR.** Final mode is a command, not an option - putting it in the wrong place silently does nothing. Pair with `iclr2026_conference.bst`:

```latex
\usepackage{iclr2026_conference, times}
% \iclrfinalcopy   % uncomment for camera-ready ONLY
% Bibliography:
\bibliographystyle{iclr2026_conference}
\bibliography{refs}
```

**AAAI.** The most constrained: defaults to **non-anonymous camera-ready** unless `\usepackage[submission]{aaai2026}` is passed; **hard-errors on `hyperref`** (plus `geometry`, `fullpage`, `authblk`, `navigator`); forbids Type 3 bitmap fonts; requires `\pdfinfo` and `\bibliographystyle{aaai2026}`. Copy AAAI's own skeleton verbatim from the author kit rather than adapting one of the above.

## 2. Contributions list

Place at the end of the introduction. Each bullet is a claim the paper substantiates, with a pointer to where:

```latex
\paragraph{Contributions.}
\begin{itemize}
  \item We identify <specific gap> in existing <approach class> (\cref{sec:related}).
  \item We propose \model, which <one-sentence mechanism> (\cref{sec:method}).
  \item We show \model{} improves <metric> by <number> over <baseline> on
        <datasets>, and ablate each component (\cref{sec:experiments}).
\end{itemize}
```

Note `\model{}` with braces before a space - without them the macro swallows the following space.

## 3. Results table

Full `booktabs` + `siunitx` conventions in [latex-architect RECIPES §6](../../languages/latex-architect/RECIPES.md#6-table-and-figure-patterns). Venue-specific additions:

```latex
\begin{table}[t]
  \centering
  \caption{\model{} outperforms all baselines on both benchmarks.
           Mean $\pm$ std over 5 seeds; best in \textbf{bold}.}
  \label{tab:main}
  \begin{tabular}{lcc}
    \toprule
    Method & Bench-A & Bench-B \\
    \midrule
    Baseline~\citep{smith2023}  & $81.4 \pm 0.6$ & $74.2 \pm 1.1$ \\
    \model{} (ours)             & $\mathbf{88.7 \pm 0.4}$ & $\mathbf{80.1 \pm 0.9}$ \\
    \bottomrule
  \end{tabular}
\end{table}
```

Three things reviewers check on sight and that this encodes: variance reported, seed count stated, and a takeaway-led caption rather than "Results".

## 4. Pre-submission checklist

Mechanical checks, runnable from the repo root before upload:

```bash
# Page count of the main text (subtract appendix pages manually)
pdfinfo build/main.pdf | grep Pages

# Every font embedded and no Type 3 bitmap fonts - AAAI rejects on either
# pdffonts columns end with: emb sub uni object_num object_gen -> emb is $(NF-4)
pdffonts build/main.pdf | awk 'NR>2 && $(NF-4)=="no" {print "NOT EMBEDDED:", $0}'
pdffonts build/main.pdf | awk 'NR>2 && $0 ~ /[[:space:]]+Type 3[[:space:]]+/ {print "TYPE 3 FONT:", $0}'

# Author metadata leaked from the editor or OS
pdfinfo build/main.pdf | grep -Ei 'Author|Creator|Producer|Title'

# Unresolved references and per-citation natbib warnings compile to "?"
grep -Ei 'undefined (reference|citation)|citation .* undefined|LaTeX Warning: Reference' build/main.log

# Deanonymization slips across root and section sources
grep -rniE 'our (previous|prior|earlier) work|github\.com/|acknowledg' main.tex sections/
```

Strip leaked metadata at build time by setting it explicitly rather than by post-processing (**NeurIPS/ICML/ICLR only - never use `hyperref` or `\hypersetup` with AAAI**, where `aaai2026.sty` hard-errors on it; use AAAI's `\pdfinfo{}` with blank/omitted `/Author` and `/Title`, or clean metadata externally with `exiftool`/`qpdf`):

```latex
\hypersetup{pdfauthor={}, pdftitle={}, pdfsubject={}, pdfkeywords={}}
```

Then the manual pass:

- [ ] Style file year matches the target venue's current year.
- [ ] Submission mode active (final/accepted toggle commented out).
- [ ] Figures legible at 100% print size and in grayscale.
- [ ] Every `\citep`/`\citet` renders correctly (no `[?]`).
- [ ] Checklist / impact / limitations sections present and consistent with the body.
- [ ] Clean checkout compiles with `latexmk` alone.

## 5. Reviewer response letter

For rebuttals and revisions, `latexdiff` produces a marked-up PDF showing exactly what changed between submission and revision - reviewers consistently rate this as reducing effort:

```bash
latexdiff --flatten submitted/main.tex revised/main.tex > diff.tex
latexmk -pdf diff.tex
```

`--flatten` is required when the document uses `\input`, otherwise only the root file is diffed.
