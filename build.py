"""Build the journal and its static PDF archive using only the standard library."""
import json
import shutil
import subprocess
from datetime import date, datetime
from html import escape
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'docs'
OUTPUT = ROOT / '_site'
ZONE = ZoneInfo('America/New_York')


def publication_time(pdf):
    # Keep the initial date when a PDF is revised in place.
    timestamp = subprocess.check_output(
        ['git', '--literal-pathspecs', 'log', '--first-parent', '--diff-filter=A',
         '-1', '--format=%ct', '--', pdf.name], cwd=pdf.parent, text=True
    ).strip()
    # Uncommitted files can be previewed locally.
    return datetime.fromtimestamp(int(timestamp) if timestamp else pdf.stat().st_mtime, ZONE)


def article(pdf):
    with pdf.open('rb') as f:
        if b'%PDF-' not in f.read(1024):
            raise ValueError(f'{pdf.name} has no PDF header. Check the uploaded file.')
    title, _, authors = pdf.stem.partition(' -- ')
    added = publication_time(pdf)
    sidecar = pdf.with_suffix('.json')
    metadata = json.loads(sidecar.read_text(encoding='utf-8')) if sidecar.exists() else {}
    published = date.fromisoformat(metadata.get('date', added.date().isoformat()))
    title = escape(metadata.get('title', title).strip())
    if not title:
        raise ValueError(f'No title for {pdf.name}')
    authors = escape(metadata.get('authors', authors).strip())
    summary = escape(metadata.get('abstract', '').strip())
    link = 'articles/' + quote(pdf.name)
    size = pdf.stat().st_size
    size_label = f'{size / 1000000:.1f} MB' if size >= 1000000 else f'{max(1, round(size / 1000))} KB'
    byline = f'<p class="byline">{authors}</p>' if authors else ''
    description = f'<p class="abstract">{summary}</p>' if summary else ''
    entry = f"""
      <article class="entry">
        <time datetime="{published}">{published.day} {published:%B %Y}</time>
        <div>
          <h3><a href="{link}">{title}</a></h3>
          {byline}
          {description}
        </div>
        <div class="pdf-links">
          <a class="outline" href="{link}" aria-label="Read {title} (PDF)">Read PDF <svg aria-hidden="true"><use href="assets/icons.svg#up-right"/></svg></a>
          <a href="{link}" download aria-label="Download {title} ({size_label})">Download · {size_label}</a>
        </div>
      </article>"""
    return published, added, entry


def build():
    papers = sorted(p for p in (SOURCE / 'articles').iterdir()
                    if p.suffix.lower() == '.pdf' and not p.name.startswith('.'))
    articles = sorted(map(article, papers), key=lambda record: record[:2], reverse=True)
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(SOURCE, OUTPUT, ignore=shutil.ignore_patterns('articles', '.DS_Store'))
    if not articles:
        print('Archive is empty.')
        return
    (OUTPUT / 'articles').mkdir()
    for pdf in papers:
        shutil.copyfile(pdf, OUTPUT / 'articles' / pdf.name)
    listing = ['''<div class="archive-tools" hidden>
        <label for="search">Search the archive</label>
        <input type="search" id="search" placeholder="Title, author, year, or keyword">
        <span role="status" id="count"></span>
      </div>''']
    year = None
    for published, _, entry in articles:
        if year != published.year:
            if year:
                listing.append('</section>')
            year = published.year
            listing.append(f'<section class="year"><h2>{year}</h2>')
        listing.append(entry)
    listing.append('</section>')
    page = OUTPUT / 'archive.html'
    source = page.read_text(encoding='utf-8')
    before, rest = source.split('<!-- archive start -->')
    _, after = rest.split('<!-- archive end -->')
    page.write_text(before + '\n'.join(listing) + after, encoding='utf-8')

    latest = f"""<section class="latest">
      <div><h2>Latest article</h2><a class="text-link" href="archive.html">View archive →</a></div>
      {articles[0][2]}
    </section>"""
    page = OUTPUT / 'index.html'
    page.write_text(page.read_text(encoding='utf-8').replace('<!-- latest articles -->', latest),
                    encoding='utf-8')
    print(f'Published {len(articles)} article(s).')


if __name__ == '__main__':
    build()
