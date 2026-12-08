# UI spec: merge versus flatten decryption, cut as keys

## Audience and job

A cryptography professor or student who knows CP-ABE by name. In under a minute they should learn what the 2007 paper set out to measure, what its operation counts say, and that a local run on a different curve ordered the two strategies the other way. Then they open one random access tree, read its operation counts and seconds, compare the two strategies, and export the record.

## Direction

- Product: a one-off study page that checks the decryption-strategy result of the CP-ABE paper on another curve and library.
- Character: exact, mechanical, a little warm.
- World: a locksmith's bench. Key blanks, brass, steel, cut codes written on a card.
- Moment: the key blade. Each strategy's operations for one tree are drawn as cuts on a brass blade.
- Signature: key-blade bitting. A pairing is a deep cut, an exponentiation a shallow cut. Flatten and merge blades sit stacked so the shorter blade (fewer pairings) reads at a glance.

## Type pairing

Baskerville for headings (weight 400, size carries hierarchy), Avenir Next for text, Menlo for figures and operation codes. Fallbacks: Georgia, system-ui, ui-monospace. Sizes: 0.875, 1, 1.25, 1.563, 2.25 rem. Body line height 1.55, headings 1.2. Sentence case everywhere.

## Palette with contrast (measured by `prt contrast palette.json`)

Light: page #f6f5f1, card #ffffff, text #1f2023 (14.93 on page), secondary #46484e (8.38), muted #5c5f66 (5.86), brass ink #6e520e for links and figures (6.69), brass mark #9a7520 for blade cuts (4.25 against 3.0 for UI), steel mark #6b6e75 (5.11), selected row #f3ead2. Dark: page #17181b, card #212327, text #ecebe6 (14.87), muted #a3a29c (6.94), brass ink #d6ad4c (8.4), brass mark #bb912e (5.4). Accent #bb912e is registered; it appears on the primary button, the selected tree, the merge blade and the mean marker in the chart, nowhere else.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 (16 on phones), 48 between sections, 12 inside a group.

## Layout archetype

Key-bench split. First screen: left column with the question, what the paper showed, what its counts predict here, and one action ("Open a tree"); right column one saved example tree drawn as two blades. Below: the study section (our curve, our result, the chart), the tree bench application, then disclosures for reproduction, methods and limits, evidence, sources and licenses. Columns stack below 56rem and at 200% text.

## Signature visualisation

SVG key blade per strategy: a bow (round end), a shank and a blade with one notch per operation in the order pairings, then exponentiations. Notch depth: pairing 60% of blade height, exponentiation 25%. Blade length grows with the operation count. Labels under the blade give the counts in text, so the drawing is never the only carrier.

## Measured chart

One dot plot: 34 dots, one per tree, at ln(t_merge / t_flatten), with a zero line, the 95% interval as a band and the mean as a brass tick. The selected tree gets a ring. A text summary sits beside it for screen readers.

## Control states

Buttons: idle brass fill with dark text, hover one step darker, focus 3px outline in text color, pressed translateY(1px), disabled 50% opacity with text "no tree selected". Tree list: radio-style buttons with `aria-pressed`, selected row tinted. Loading: status line with `aria-busy`. Error: explained message with Retry.

## Motion

One user-started playback that steps the chart ring through the 34 trees at 600 ms per tree and stops at the last; Pause button; pauses when the tab hides; under reduced motion the Play button is hidden and the full chart shows. No other motion.

## Copy tone

Plain statements with denominators, setting named in each heading ("on BLS12-381 in py_ecc", "on the paper's curve"). The differing result is framed as a difference in setup.

## References and the decision each informed

1. A locksmith's key code card: cut depths written as digits beside the blade, which set the monospace operation code under each blade.
2. Figure 3(c) of the paper: decryption time against leaves for three strategies, which set the comparison to flatten versus merge only and the per-tree unit.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used rarely, no uppercase tracked labels, one main chart.
4. Tufte-style dot strip plots: one dot per case on a shared axis, which set the chart form over bars.
