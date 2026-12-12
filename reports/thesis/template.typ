// Shared layout for the thesis: page, fonts, heading numbering, running heads,
// footnotes, and per-chapter numbering of figures, tables and equations.
// The two-sided book layout follows paper 06 in
// docs/papers/precedented_papers/.

#let main-title(it) = text(size: 21pt, weight: "semibold", hyphenate: false, it)

// The SEEE wordmark PNG carries a wide transparent margin: the ink sits at
// x 7.7-92.2 percent and y 32.3-58.1 percent of the file. Trim it at render
// time so the two logos balance, leaving the asset itself untouched.
// `h` is the height of the ink, not of the file.
#let seee-logo(h) = box(
  width: 3.466 * h,
  height: h,
  clip: true,
  // `place` anchors to the box, unlike `move`, which breaks under an outer
  // horizon or right alignment. Both image dimensions are fixed so that the
  // image is not shrunk to fit the box.
  place(
    top + left,
    dx: -0.316 * h,
    dy: -1.249 * h,
    image("images/seee_logo.png", width: 4.101 * h, height: 3.871 * h),
  ),
)

#let hust-logo(h) = image("images/hust_logo.png", height: h)

// "Chapter 1" at level 1, "1.3" and "1.3.4" below it.
#let chapter-numbering(..n) = {
  let parts = n.pos()
  if parts.len() == 1 { "Chapter " + str(parts.at(0)) } else { parts.map(str).join(".") }
}

#let chapter-number() = counter(heading).get().first()

// "Appendix A" at level 1, "A.1" and "A.1.2" below it. Switch with #appendix().
#let appendix-numbering(..n) = {
  let parts = n.pos()
  let letter = numbering("A", parts.at(0))
  if parts.len() == 1 { "Appendix " + letter } else {
    (letter, ..parts.slice(1).map(str)).join(".")
  }
}

#let in-appendix = state("in-appendix", false)

#let appendix(body) = {
  counter(heading).update(0)
  in-appendix.update(true)
  set heading(numbering: appendix-numbering)
  body
}

// "2.1" in the chapters, "A.1" in the appendices.
//
// The chapter is baked into the counter value itself (chapter * 100 + index,
// plus 10000 in the appendices) rather than read from the heading counter.
// A numbering function is also called while the outlines are laid out, where
// the ambient heading counter is still 0, which is what turns every entry of
// the List of Tables into "Table 0.1". Deriving the chapter from `n` alone
// keeps the body and the outlines in agreement.
#let element-numbering(n) = {
  if n >= 10000 {
    numbering("A.1", calc.floor((n - 10000) / 100), calc.rem(n, 100))
  } else {
    numbering("1.1", calc.floor(n / 100), calc.rem(n, 100))
  }
}

#let reset-element-counters() = context {
  let c = counter(heading).get().first()
  let base = if in-appendix.get() { 10000 + c * 100 } else { c * 100 }
  counter(figure.where(kind: image)).update(base)
  counter(figure.where(kind: table)).update(base)
  counter(figure.where(kind: raw)).update(base)
  counter(math.equation).update(base)
}

// Placeholder body text, so that running heads, footnotes and spacing can be
// checked before the chapters are written. Set `draft` to false to silence it;
// every call disappears, leaving the real prose behind.
#let draft = true
// The public copy is built with `typst compile --input public=true`: final mode, no student ID.
#let public = sys.inputs.at("public", default: "false") == "true"
#let draft = draft and not public
#let ph(n) = if draft { lorem(n) }
#let phnote(body) = if draft { footnote(body) }
// A scaffold sentence: shown while drafting and gone in the final build, so a
// sentence whose citations or cross-references are not written yet cannot reach
// the PDF half-formed ("runs from  to ,"). Wrap the WHOLE sentence, not its parts.
#let phs(body) = if draft { body }
#let phcite(..keys) = if draft { keys.pos().map(k => cite(k)).join([ ]) }
#let phref(name) = if draft { ref(label(name)) }

#let phfig(name, caption) = if draft {
  [#figure(
    rect(
      width: 100%,
      height: 110pt,
      fill: luma(247),
      stroke: 0.5pt + luma(160),
      align(center + horizon, text(fill: luma(110))[placeholder figure]),
    ),
    caption: caption,
    kind: image,
    supplement: [Figure],
  )#label(name)]
}

#let phtab(name, caption) = if draft {
  [#figure(
    table(
      columns: 4,
      align: (left, right, right, right),
      table.header([Series], [Estimate], [Std. error], [$p$]),
      [Brent], [--], [--], [--],
      [WTI], [--], [--], [--],
      [SC], [--], [--], [--],
      table.hline(),
    ),
    caption: caption,
    kind: table,
    supplement: [Table],
  )#label(name)]
}

#let phcode(name, caption, body) = if draft {
  [#figure(body, caption: caption, kind: raw, supplement: [Listing])#label(name)]
}

// Running-head label, e.g. "Chapter 1.  Introduction" or "1.2.  Motivation".
#let head-label(h) = {
  let n = counter(heading).at(h.location())
  if h.numbering == none { h.body } else { [#numbering(h.numbering, ..n). #h.body] }
}

// Pages carrying a chapter or front-matter opening take no running head, and
// print the page number at the foot instead.
#let opening-page(pg) = query(heading.where(level: 1)).any(h => h.location().page() == pg)

// Opening a chapter on a recto can leave a blank verso behind. Each level-1
// heading drops a <chapter-end> marker on the last page of the preceding
// chapter, so a page with a marker just before it and a chapter just after it
// is one of those blanks, and takes neither a head nor a page number.
#let filler-page(pg) = {
  let ends = query(<chapter-end>).map(m => m.location().page())
  let opens = query(heading.where(level: 1)).map(h => h.location().page())
  ends.contains(pg - 1) and opens.contains(pg + 1) and not opens.contains(pg)
}

#let in-front-matter(pg) = {
  let numbered = query(heading.where(level: 1)).filter(h => h.numbering != none)
  numbered.len() == 0 or numbered.first().location().page() > pg
}

#let running-head() = context {
  let pg = here().page()
  if pg == 1 or opening-page(pg) or in-front-matter(pg) or filler-page(pg) { return }

  // Any level-1 heading, so that the References continuation page is headed
  // "References" rather than the last appendix.
  let ch = query(heading.where(level: 1)).filter(h => h.location().page() <= pg).last()
  let secs = query(heading.where(level: 2)).filter(h => (
    h.location().page() <= pg and h.location().page() >= ch.location().page()
  ))
  let sec = if secs.len() > 0 { secs.last() } else { ch }
  let n = counter(page).display()

  block(
    width: 100%,
    stroke: (bottom: 0.5pt),
    inset: (bottom: 4pt),
    text(size: 10pt, if calc.even(pg) {
      [#n #h(1fr) #head-label(ch)]
    } else {
      [#head-label(sec) #h(1fr) #n]
    }),
  )
}

#let running-foot() = context {
  let pg = here().page()
  // The title page is counted but its number is not printed.
  if pg == 1 or filler-page(pg) { return }
  if opening-page(pg) or in-front-matter(pg) { align(center, counter(page).display()) }
}

#let thesis(body) = {
  set page(
    paper: "a4",
    margin: (inside: 3.2cm, outside: 2.3cm, top: 2.5cm, bottom: 2.5cm),
    binding: left,
    numbering: "i",
    header: running-head(),
    footer: running-foot(),
  )
  set text(font: "Times New Roman", size: 12pt, lang: "en")
  set par(justify: true, leading: 0.8em, first-line-indent: 1.5em)

  set footnote(numbering: "1")
  set footnote.entry(separator: line(length: 35%, stroke: 0.5pt), gap: 0.65em, indent: 1.2em)
  show footnote.entry: set text(size: 9.5pt)

  // A reference to a chapter prints "Chapter 4" (the numbering already says
  // so) and to anything below it "Section 4.3". The default supplement would
  // print "Section Chapter 4" for a chapter.
  set heading(numbering: chapter-numbering)
  show heading.where(level: 1): set heading(supplement: none)
  show heading.where(level: 1): it => {
    set par(first-line-indent: 0pt, justify: false)
    [#metadata(none)<chapter-end>]
    if it.numbering == none {
      // Front matter: Acknowledgements, Abstract, the outlines, References.
      pagebreak(weak: true)
      block(above: 0pt, below: 1.4em, width: 100%, align(center, text(size: 17pt, weight: "bold", it.body)))
    } else {
      pagebreak(to: "odd", weak: true)
      reset-element-counters()
      v(100pt)
      block(above: 0pt, below: 30pt)[
        #text(size: 25pt, weight: "bold")[
          #context numbering(it.numbering, ..counter(heading).get())
        ]
        #v(41pt, weak: true)
        #text(size: 25pt, weight: "bold", it.body)
      ]
    }
  }
  show heading.where(level: 2): it => { set par(first-line-indent: 0pt, justify: false); block(above: 37pt, below: 23pt, text(size: 17.2pt, weight: "bold", it)) }
  show heading.where(level: 3): it => { set par(first-line-indent: 0pt, justify: false); block(above: 24pt, below: 10pt, text(size: 14.3pt, weight: "bold", it)) }

  // Figure 2.1, Table 2.1, equation (2.1): reset at every chapter.
  set figure(numbering: element-numbering)
  show figure.where(kind: table): set figure.caption(position: top)
  // A caption is a paragraph, not a title. Left unset, Typst centres it, which
  // on a four-line table caption leaves the last line stranded mid-page.
  show figure.caption: set align(left)
  show figure.caption: set par(justify: true)
  // A figure is a NON-breakable block by default, so a table longer than one
  // page is silently truncated at the page edge with no warning -- T2's 303
  // rows rendered as roughly 40, dropping every SC row. Verified by compiling
  // with a 40-row and a 303-row T02: both produced exactly 45 pages.
  show figure: set block(breakable: true)

  // Horizontal rules only, in the booktabs manner: a rule above the header, a
  // lighter one under it, and one closing the table. No vertical rules at all.
  //
  // The closing rule cannot come from this `stroke` function, which is called
  // per cell and cannot know which row is last, so every table ends with an
  // explicit `table.hline()`. That is the one thing a new table has to remember.
  set table(
    inset: (x: 4pt, y: 3.6pt),
    stroke: (_, y) => (
      left: none,
      right: none,
      bottom: none,
      top: if y == 0 { 0.7pt } else if y == 1 { 0.4pt } else { none },
    ),
  )
  // Justification and hyphenation are for running prose, not for cells. Left on,
  // they broke T4's ten columns into "Win-/dow", "Quan-/tity" and a three-line
  // "Shang-/hai SC,/ USD", which tripled the row heights and pushed the table
  // onto a second page away from its caption.
  show table: set par(justify: false, leading: 0.52em)
  show table: set text(size: 9.3pt, hyphenate: false)
  // The header row is bold. A text weight does not reach maths ($n$, $p$), so the maths in the header
  // is thickened with a thin outline instead of being rebuilt, which would match its own rule.
  show table.cell.where(y: 0): set text(weight: "bold")
  show table.cell.where(y: 0): it => {
    show math.equation: set text(stroke: 0.35pt)
    it
  }

  set math.equation(numbering: n => [(#element-numbering(n))])

  body
}

// Inline scalars come from reports/thesis/tables/numbers.json, never typed by hand
// (`ARCHITECTURE.md` invariant 6). Tables load from CSV at the point of use, e.g.
//   #figure(table(..), caption: [..]) with csv("tables/T09_vecm_replication.csv")
#let nums = json("tables/numbers.json")
#let num(key, digits: 3) = {
  let v = nums.at(key, default: none)
  if v == none { text(fill: red)[?#key] } else if type(v) == float {
    str(calc.round(v, digits: digits))
  } else { str(v) }
}
// A count with thousands separators ("2,000"), for the chapters that quote counts of 1,000 or more.
#let commas(s) = {
  let cs = s.clusters()
  cs.enumerate().map(((i, c)) => if i > 0 and calc.rem(cs.len() - i, 3) == 0 { "," + c } else { c }).join()
}
#let cnt(key) = commas(str(nums.at(key)))

// The band after the closure, counted only at the delays where the test of linearity after the closure
// rejects at 5 per cent, since where it does not no threshold is identified. Read from the headline arm
// of T32 (columns 0 arm, 3 currency, 13 delay, 44 p of the sup-Wald test) and from T33 (0 currency,
// 1 delay, 21 the claim on independent draws, 28 the claim on blocks). Keys: USD-linear, USD-claim,
// USD-claim-block and the same for CNY.
#let band-post = {
  let lin = csv("tables/T32_tar_postbreak.csv").slice(1)
    .filter(r => r.at(0) == "Pre-war relation, centred at zero")
    .map(r => (r.at(3), r.at(13), float(r.at(44)) < 0.05))
  let cmp = csv("tables/T33_tar_comparison.csv").slice(1)
  assert(lin.len() == cmp.len(), message: "T32's headline arm and T33 must hold the same delays")
  let rejects(r) = lin.find(l => l.at(0) == r.at(0) and l.at(1) == r.at(1)).at(2)
  let out = (:)
  for cur in ("USD", "CNY") {
    let rows = cmp.filter(r => r.at(0) == cur)
    out.insert(cur + "-linear", str(rows.filter(rejects).len()))
    out.insert(cur + "-claim", str(rows.filter(r => r.at(21) == "true" and rejects(r)).len()))
    out.insert(cur + "-claim-block", str(rows.filter(r => r.at(28) == "true" and rejects(r)).len()))
  }
  out
}

// A date key from numbers.json written the way prose writes it: 12 March 2026.
// The pipeline keeps dates as ISO strings so they sort and compare; prose should
// not show them that way.
#let longdate(key) = {
  let v = nums.at(key, default: none)
  if v == none { text(fill: red)[?#key] } else {
    let p = v.split("-").map(int)
    datetime(year: p.at(0), month: p.at(1), day: p.at(2)).display("[day padding:none] [month repr:long] [year]")
  }
}
