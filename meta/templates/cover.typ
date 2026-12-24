// Cover, imprint, table of contents, and the page/heading rules of the book.

#set text(lang: "en", hyphenate: true)
#set par(justify: true, leading: 0.62em)
#show raw: set text(font: "DejaVu Sans Mono", size: 8.5pt)
#show link: set text(fill: btp-accent)

// Headings: sans-serif; every chapter starts on a new page.
#show heading: set text(font: btp-sans, weight: "semibold", fill: luma(25))
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  v(2.2cm)
  block(below: 0.6em, text(size: 20pt, it.body))
}
#show heading.where(level: 2): set text(size: 13pt)
#show heading.where(level: 3): set text(size: 11pt)

// Tables and quotes in the sans-serif face, slightly smaller.
#show table: set text(font: btp-sans, size: 8pt)
#show table: set par(justify: false)
#show quote: set text(size: 9.5pt)

// Running header with the current chapter (hidden on chapter openers), page number in the footer.
#set page(
  header: context {
    let here-page = here().page()
    let openers = query(heading.where(level: 1)).filter(h => h.location().page() == here-page)
    if openers.len() > 0 or here-page <= 3 { return none }
    let prev = query(heading.where(level: 1).before(here()))
    if prev.len() == 0 { return none }
    set text(font: btp-sans, size: 8pt, fill: luma(110))
    grid(columns: (1fr, auto), [Beyond the Prompt], prev.last().body)
    v(-0.5em)
    line(length: 100%, stroke: 0.4pt + luma(200))
  },
  footer: context {
    if here().page() <= 2 { return none }
    set text(font: btp-sans, size: 8pt, fill: luma(110))
    align(center, counter(page).display())
  },
)

// ---- Cover ----
#page(header: none, footer: none, margin: (x: 2.4cm, top: 5cm, bottom: 2.4cm))[
  #block(width: 100%, inset: (left: 0pt))[
    #line(length: 3cm, stroke: 3pt + btp-accent)
    #v(0.8cm)
    #text(font: btp-sans, size: 34pt, weight: "bold", fill: luma(20))[Beyond the Prompt]
    #v(0.4cm)
    #text(font: btp-sans, size: 15pt, fill: luma(60))[Engineering, Running and Leading AI in Real Organizations:]
    #linebreak()
    #text(font: btp-sans, size: 15pt, fill: luma(60))[Building Systems People Can Trust]
    #v(2.5cm)
    #text(font: btp-sans, size: 13pt, weight: "semibold")[Ahmed AbdElghaffar Farag]
    #v(0.3cm)
    #text(font: btp-sans, size: 10pt, fill: luma(90))[First edition · December 2026]
  ]
  #align(bottom)[
    #text(font: btp-sans, size: 9pt, fill: luma(90))[A field book for AI engineering, AI systems, forward deployed and AI product roles]
  ]
]

// ---- Imprint ----
#page(header: none, footer: none)[
  #set text(font: btp-sans, size: 8.5pt, fill: luma(70))
  #align(bottom)[
    *Beyond the Prompt* — Engineering, Running and Leading AI in Real Organizations: Building Systems People Can Trust \
    First edition, December 2026 \
    © 2026 Ahmed AbdElghaffar Farag

    Text licensed under Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0). Lab code licensed under the MIT License.

    All companies, people, projects and data in the examples and labs are fictional. Product names belong to their owners. Version-specific facts are marked [VERIFY] with a date; check them against current documentation.

    Website, labs and issue tracker: see the repository linked from the website.
  ]
]

// ---- Contents ----
#page(header: none)[
  #text(font: btp-sans, size: 20pt, weight: "semibold")[Contents]
  #v(0.8cm)
  #set text(font: btp-sans, size: 9.5pt)
  #outline(title: none, depth: 1, indent: 0pt)
]
#counter(page).update(1)
