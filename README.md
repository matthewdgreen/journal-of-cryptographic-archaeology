# Journal of Cryptographic Archeology

[Journal website](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/) · [Article archive](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/archive.html) · [Author guidelines](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/guidelines.html) · [Submission portal](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/submit.html)

The journal welcomes new discoveries in the history of cryptography over the past 100 years. AI-written and AI-assisted articles are welcome if they are readable and explicitly disclose AI use.

**Authors** should use the submission portal. Do not put manuscripts, contact details, or draft files in this public repository.

## Publish an article

1. Name the final PDF `Article Title -- Author Name.pdf`. Use a space on either side of the two hyphens. For example, `The Missing Ledger -- Jane Smith and Alex Brown.pdf`.
2. [Upload the PDF on GitHub](https://github.com/matthewdgreen/journal-of-cryptographic-archeology/upload/main/docs/articles) and choose **Commit changes** on `main`. Only upload material ready to be public.
3. Wait for [Publish journal](https://github.com/matthewdgreen/journal-of-cryptographic-archeology/actions/workflows/pages.yml) to finish. Check the [archive](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/archive.html). The latest article also appears on the homepage.

Every PDF directly in `docs/articles/` is published. You can upload several at once. If you omit the separator, the filename becomes the title and the byline is omitted. The publication date is the first commit adding that filename, in New York time. For a correction, replace the PDF under the same name to preserve the date and link.

### Optional article details

For long titles, special punctuation, a different publication date, or an abstract, upload a matching JSON file. For example, upload `ledger.pdf` and `ledger.json` together. Each field is optional. Dates affect display and sorting only. Files are public as soon as you commit them.

```json
{
  "title": "The Missing Ledger: A Discovery in the Archives",
  "authors": "Jane Smith and Alex Brown",
  "date": "2026-12-26",
  "abstract": "A brief description of the discovery."
}
```

## Opening submissions

Set `editorialEmail` in [docs/config.js](docs/config.js) to the public journal address and commit the change to `main`. For example, replace the empty string with the real inbox in the following line.

```js
const editorialEmail = "editor@example.org";
```

The address will be public. Never put credentials in the file. Set the string back to `""` to return to draft-only mode.

The portal prepares an email in the browser. With an inbox configured, authors can open a draft in their mail app or copy the text into webmail. For long messages, the portal offers copy only to avoid truncation. Authors provide a manuscript link or attach a file in their mail app, then send it themselves. The site has no server-side storage, file upload, or delivery confirmation. Downloaded JSON drafts are private to whoever holds the file and include contact details, any manuscript link, and disclosure.

## Maintenance

GitHub Actions runs `build.py` on pushes to `main` and deploys the resulting `_site` directory to GitHub Pages. Edit the HTML, CSS, and JavaScript in `docs`. To preview changes locally, use Python 3.9 or later from the repository root. Rerun the build after each edit.

```sh
python3 build.py
python3 -m http.server 43731 --bind 127.0.0.1 --directory _site
```

Visit [localhost](http://127.0.0.1:43731/). With Python Playwright and Google Chrome installed, run `python3 tests/site.py` in a second terminal. Tests simulate both inbox states inside the browser and never send an email.

## Artwork and typography

The rotor machine is an AI-generated illustration and should not be used as historical evidence. DM Sans and Source Serif 4 are self-hosted from Fontsource under the SIL Open Font License. The license files are in [docs/assets/fonts](docs/assets/fonts).
