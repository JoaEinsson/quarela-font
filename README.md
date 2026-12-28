# Quarela

![Quarela set in Display Light with the alternate Q](docs/images/quarela.png)

Quarela started with a magazine page. The headline needed a fine line, the opening paragraph needed a drop cap, and the rest of the story had to hold up at 11 points.

That last part is why there are two cuts. **Display** keeps the thin crossbars and the sharp changes in stroke width. **Text** has a taller lowercase and sturdier strokes. Set a line of each at the same size and look at the opening of the *e*.

[Try the fonts online](https://joaeinsson.github.io/quarela-font/) · [Read a sample article](examples/article.html) · [Build from source](BUILD.md)

The tester also works offline from [docs/index.html](docs/index.html). Download the repository to open the sample article, which reads the web fonts from the neighbouring `fonts` folder.

## Pick a cut

| Family | Fixed weights | Variable range |
| --- | --- | --- |
| Quarela Display | Light, Regular | 300–400 |
| Quarela Text | Regular, Medium, SemiBold, Bold | 400–700 |

Every weight has an italic. Display and Text are separate families, so you can change the weight of a headline without changing its proportions to those of the body copy.

For desktop use, start with the four [variable TTFs](fonts/variable). If your application works better with fixed weights, install either the [static TTFs](fonts/ttf) or the [OTFs](fonts/otf). Installing both static formats gives you duplicate styles.

## Set a page

Copy [fonts/web](fonts/web) into your project. Keep each stylesheet next to its WOFF2 files. This example assumes the HTML file sits next to the `fonts` folder.

```html
<link rel="stylesheet" href="fonts/web/variable/quarela-variable.css">

<article>
  <h1>Quarter <em>past six</em></h1>
  <p class="quarela-initial">Quietly, so as not to wake my father,
    I eased the kitchen window up an inch.</p>
</article>
```

```css
article {
  max-width: 56ch;
  font: 425 1.125rem/1.55 "Quarela Text Variable", sans-serif;
  font-variant-numeric: oldstyle-nums;
}

h1 {
  font: 335 clamp(2.5rem, 8vw, 7rem)/1.06 "Quarela Display Variable", sans-serif;
  font-feature-settings: "ss01" 1;
}
```

The long tail on the *Q* comes from `ss01`. The `quarela-initial` class applies `ss03` to the first letter only. Put that feature on the whole paragraph and every letter that has a frame will get one.

For fixed weights, use [quarela.css](fonts/web/static/quarela.css) and drop “Variable” from the family names.

With a bundler, install [`quarela-font`](https://www.npmjs.com/package/quarela-font) via `npm install quarela-font` (see the [web package](fonts/web/README.md)), or link directly from jsDelivr:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/quarela-font@2/variable/quarela-variable.css">
```

## Letterforms

![Default ARQG and a grey day beside their alternates, with framed Q, É, R and Ã](docs/images/alternates.png)

| Feature | Try it with |
| --- | --- |
| `ss01` · Alternate capitals | `A GREY QUARTER` changes the A, G, Q and R |
| `ss02` · Alternate lowercase | `a grey day` switches the a, g and y |
| `ss03` · Framed initials | `É`, `Ç` and `Ã` are among the 110 initials |
| `liga` · Common ligatures | `office`, `afflict`, `film`, `flower`, `off` |
| `smcp` and `c2sc` · Small caps | `São Luís` in small caps or all small caps |
| `onum` and `tnum` · Figures | Oldstyle figures for a date in prose, tabular figures for a column of prices |
| `frac` · Fractions | `17/32` becomes a fraction. A date like `25/12/2026` stays a date. |

```css
.byline { font-variant-caps: all-small-caps; }
.price  { font-variant-numeric: tabular-nums; }
.recipe { font-variant-numeric: diagonal-fractions; }
```

Each style has 652 glyphs covering [352 Unicode characters](docs/characters.txt), including Latin letters with accents, combining marks, punctuation and currency signs.

## License

Copyright 2026 [JoaEinsson](https://github.com/JoaEinsson). The entire project is released under the [SIL Open Font License 1.1](OFL.txt), with no Reserved Font Names.

You can use Quarela in commercial work. Your book, site or artwork keeps its own license. If you redistribute the fonts, include the copyright notice and the OFL. Modified fonts must stay under the OFL. The fonts cannot be sold on their own.
