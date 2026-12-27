# Journal of Cryptographic Archaeology

[Journal website](https://cryptoarchaeology.org/) · [Article archive](https://cryptoarchaeology.org/archive.html) · [Author guidelines](https://cryptoarchaeology.org/guidelines.html) · [Submission portal](https://cryptoarchaeology.org/submit.html)

The journal welcomes new discoveries in the history of cryptography over the past 100 years. AI-written and AI-assisted articles are welcome if they are readable and explicitly disclose AI use.

## Submit an article

One- and two-page papers are welcome. Submit one PDF with up to 12 pages for the paper, excluding references and appendices. Appendices can be any length. Reviewers may skip them, so include all essential evidence in the main paper. Formatting is flexible. See the [optional LaTeX template](docs/templates/jca-article.tex) and [compiled preview](docs/templates/jca-article.pdf).

[Open an article submission issue](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/issues/new?template=article.yml) and attach your PDF or link to a public copy. Use the article title as the issue title. The [submission portal](https://cryptoarchaeology.org/submit.html) also lets you prepare a draft locally. Keep the draft JSON on your device.

Alternatively, fork this repository, add your PDF under `docs/articles/` as `Article Title -- Author Name.pdf`, then [open a pull request](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/compare) against `main`. Complete the article template. Use the same issue or branch for revisions.

**Both routes are public.** Check the manuscript, its metadata, and any links before uploading. Include author names, the discovery and evidence, and an explicit AI statement. Keep private contact details out of the submission.

## Review submissions

- [Submission issues](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/issues?q=is%3Aissue+is%3Aopen+label%3Asubmission) carry the `submission` label. For accepted work, publish the approved PDF using the steps below, then close the issue with a link to the published PDF. Closing an issue alone never adds it to the archive.
- [Pull requests](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/pulls) publish on merge to `main`. Review the PDF and all changed files before merging. An article submission should add only its PDF and optional matching metadata. Close declined PRs without merging.

### Submission alerts

[Check article submissions](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/actions/workflows/submissions.yml) runs on Mondays and Thursdays at 9:17 a.m. New York time. It checks open issues and pull requests for the `submission` label. It also recognizes the journal form headings on issues and looks for added, revised, or renamed PDFs directly in `docs/articles/` on pull requests. This includes draft pull requests. It skips closed items and ignores PDF deletions. It assigns new submissions to @matthewdgreen through GitHub Actions, which makes the assignment public and triggers GitHub’s notification system. Existing assignments stay in place. Removing the editor from a still-open submission makes it eligible again.

To receive email, enable email for participating notifications in [GitHub notification settings](https://github.com/settings/notifications). The workflow does not send separate email or post comments. It never opens attachments or changes the archive.

To inspect the queue locally with the GitHub CLI, run `python3 check_submissions.py`. Use **Run workflow** on GitHub to run the scan and assign pending submissions immediately. GitHub can disable scheduled workflows after 60 days of repository inactivity. Use **Enable workflow** on the same page to restart it.

## Publish an article

1. Name the final PDF `Article Title -- Author Name.pdf`. Use a space on either side of the two hyphens. For example, `The Missing Ledger -- Jane Smith and Alex Brown.pdf`.
2. [Upload the PDF on GitHub](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/upload/main/docs/articles) and choose **Commit changes** on `main`. Only upload material ready to be public.
3. Wait for [Publish journal](https://github.com/matthewdgreen/journal-of-cryptographic-archaeology/actions/workflows/pages.yml) to finish. Check the [archive](https://cryptoarchaeology.org/archive.html). The latest article also appears on the homepage.

Every PDF directly in `docs/articles/` is published. You can upload several at once. If you omit the separator, the filename becomes the title and the byline is omitted. The publication date is the first commit adding that filename to the main branch, in New York time. For a correction, replace the PDF under the same name to preserve the date and link.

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

## Maintenance

GitHub Actions runs `build.py` on pushes to `main` and deploys the resulting `_site` directory to GitHub Pages. Edit the HTML, CSS, and JavaScript in `docs`. To preview changes locally, use Python 3.9 or later from the repository root. Rerun the build after each edit.

```sh
python3 build.py
python3 -m http.server 43731 --bind 127.0.0.1 --directory _site
```

Visit [localhost](http://127.0.0.1:43731/). With Python Playwright and Google Chrome installed, run `python3 tests/site.py` in a second terminal. Tests check the GitHub links and draft handling without opening a public issue or pull request.

### Update the optional LaTeX template

Edit `docs/templates/jca-article.tex`. Run `pdflatex -output-directory=/tmp docs/templates/jca-article.tex` twice to resolve citations, check the output, and copy the resulting PDF to `docs/templates/jca-article.pdf`. Only manuscripts in `docs/articles/` appear in the archive.

## Artwork and typography

The rotor machine is an AI-generated illustration and should not be used as historical evidence. DM Sans and Source Serif 4 are self-hosted from Fontsource under the SIL Open Font License. The license files are in [docs/assets/fonts](docs/assets/fonts).
