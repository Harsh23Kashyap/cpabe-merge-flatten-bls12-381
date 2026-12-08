# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the QA screenshots desktop-home.png and phone-text-250.png (top section) after the second QA run. Screens looked at: 2 of the 3 allowed.

## Direction

- Product: a one-off study page that checks the decryption-strategy result of the CP-ABE paper on another curve and library.
- Character: exact, mechanical, a little warm.
- World: a locksmith's bench, brass and steel key blanks.
- Moment: the key blades, one per strategy, cut by operation counts.
- Signature: key-blade bitting, a deep cut per pairing and a shallow cut per exponentiation.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or neon borders. One accent (brass) on the primary buttons, the merge blade, the selected tree and the chart mean. Borders are 10% hairlines. None found.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, tabular figures in mono. None found.
- Icons: no emoji; one flat key glyph in the wordmark. None found.
- Spacing: values on the 4px scale; one card padding (24). None found.
- Copy: no exclamation marks, no hype words, headings name their setting. None found.
- Components: one chart, one series in steel with the brass mean; no badges or pills. None found.
- Motion: one user-started, finite playback; hidden under reduced motion. None found.

## Found and fixed

- Desktop paragraphs hyphenated mid-word ("at-tribute", "expo-nentiations"), which read as noise at full width. Hyphenation now applies only below 40rem, where it keeps 250% text from overflowing.
- The monospace wordmark hyphenated at 250% text ("decryp-tion"). Hyphenation is off for the wordmark.

## Left as is

- The tree list scrolls inside its card on desktop, so the last visible row is cut at the card edge; this signals that the list scrolls.
- The phone screenshot at 250% text is a long single column; it reads in order with no clipped words in the section checked.
