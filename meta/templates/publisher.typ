// Beyond the Prompt — technical-publisher style for the PDF edition (Typst).
// Loaded by Quarto as include-in-header; the show/set rules are applied in cover.typ.

#let btp-accent = rgb("#1f5f8b")
#let btp-sans = ("DejaVu Sans", "Liberation Sans")
#let btp-in-appendix = state("btp-appendix", false)

// Progress bar under each chapter title: "Chapter n of total".
#let btp-progress(n, total) = {
  let frac = (n + 1) / (total + 1)
  block(above: 0.4em, below: 1.6em, {
    grid(columns: (1fr, auto), column-gutter: 0.8em, align: horizon,
      box(width: 100%, height: 4pt, radius: 2pt, fill: luma(225),
        box(width: frac * 100%, height: 4pt, radius: 2pt, fill: btp-accent)),
      text(font: btp-sans, size: 8pt, fill: luma(90))[Chapter #n of #total])
  })
}

#let btp-appendix-start() = {
  btp-in-appendix.update(true)
}
