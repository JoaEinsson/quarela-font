# Quarela for the web

Self-hosted WOFF2 files for Quarela Display and Quarela Text by JoaEinsson.
Choose one stylesheet in a project that bundles CSS and font files.

```js
import "quarela-font/variable.css";
```

```css
article {
  font: 425 1.125rem/1.55 "Quarela Text Variable", sans-serif;
}

h1 {
  font: 335 clamp(3rem, 8vw, 7rem)/1.06 "Quarela Display Variable", sans-serif;
  font-feature-settings: "ss01" 1;
}
```

Display takes weights from 300 to 400. Text takes weights from 400 to 700.
Each has a separate italic file. To use fixed weights, import
`quarela-font/static.css` and use the family names `Quarela Display`
and `Quarela Text`.

The stylesheets also define `.quarela-display`, `.quarela-text` and
`.quarela-initial`. Put the last class on the first paragraph of an article
to frame the opening letter.

Licensed under the SIL Open Font License 1.1. Keep OFL.txt with the files you redistribute.
