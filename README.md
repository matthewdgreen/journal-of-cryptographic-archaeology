# Journal of Cryptographic Archeology

[Journal website](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/) · [Author guidelines](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/guidelines.html) · [Submission portal](https://matthewdgreen.github.io/journal-of-cryptographic-archeology/submit.html)

The journal welcomes new discoveries in the history of cryptography over the past 100 years. AI-written and AI-assisted articles are welcome if they are readable and explicitly disclose AI use.

**Authors** should use the submission portal. Do not put manuscripts, contact details, or draft files in this public repository.

## Opening submissions

Set `editorialEmail` in [docs/config.js](docs/config.js) to the public journal address and commit the change to `main`. For example, replace the empty string with the real inbox in the following line.

```js
const editorialEmail = "editor@example.org";
```

The address will be public. Never put credentials in the file. Set the string back to `""` to return to draft-only mode.

The portal prepares an email in the browser. With an inbox configured, authors can open a draft in their mail app or copy the text into webmail. For long messages, the portal offers copy only to avoid truncation. Authors provide a manuscript link or attach a file in their mail app, then send it themselves. The site has no server-side storage, file upload, or delivery confirmation. Downloaded JSON drafts are private to whoever holds the file and include contact details, any manuscript link, and disclosure.

## Maintenance

GitHub Pages serves the `docs` directory from `main` without a build step. Edit the HTML, CSS, and JavaScript directly. The shared header and footer appear in each of the four HTML files. For a local preview, run the following from the repository root.

```sh
python3 -m http.server 43731 --bind 127.0.0.1 --directory docs
```

Visit [localhost](http://127.0.0.1:43731/). With Python Playwright and Google Chrome installed, run `python3 tests/site.py` in a second terminal. Tests simulate both inbox states inside the browser and never send an email.

## Artwork and typography

The rotor machine is an AI-generated illustration and should not be used as historical evidence. DM Sans and Source Serif 4 are self-hosted from Fontsource under the SIL Open Font License. The license files are in [docs/assets/fonts](docs/assets/fonts).
