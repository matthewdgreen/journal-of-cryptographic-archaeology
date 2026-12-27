"""Browser checks using Playwright and Chrome. No message is sent."""
import json
import sys
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright, expect

base = sys.argv[1].rstrip('/') + '/' if len(sys.argv) > 1 else 'http://127.0.0.1:43731/'
errors = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome')
    page = browser.new_page()
    page.set_default_timeout(6000)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: errors.append(response.url) if response.status >= 400 else None)
    for path in ('', 'archive.html', 'guidelines.html', 'about.html', 'submit.html'):
        page.goto(base + path)
        page.evaluate('document.fonts.ready')
        journal = 'Journal of Cryptographic Archaeology'
        assert page.title().endswith(journal)
        expect(page.locator('footer .wrap > a')).to_have_text(journal)
        if not path:
            expect(page.locator('#journal')).to_contain_text('Archaeology')
        expect(page.locator('nav a[href="archive.html"]')).to_have_count(1)
        if path in ('guidelines.html', 'submit.html'):
            expect(page.locator('main')).to_contain_text('12-page' if path == 'guidelines.html' else '12 pages')
            with page.expect_download() as source:
                page.locator('a[download][href="templates/jca-article.tex"]').click()
            assert source.value.suggested_filename == 'jca-article.tex'
            assert r'\documentclass' in source.value.path().read_text()
            href = page.locator('a[href="templates/jca-article.pdf"]').get_attribute('href')
            preview = page.request.get(base + href)
            assert preview.ok and preview.body().startswith(b'%PDF-')
        if path == 'archive.html':
            expect(page.locator('.entry a[href*="jca-article.pdf"]')).to_have_count(0)
            entries = page.locator('.entry')
            if entries.count():
                query = page.locator('#search')
                query.fill('no results for this test query 9d490')
                expect(page.locator('#count')).to_have_text('No matches')
                expect(page.locator('.year:visible')).to_have_count(0)
                query.fill(entries.first.locator('h3').text_content())
                expect(entries.first).to_be_visible()
                query.clear()
                expect(page.locator('.entry:visible')).to_have_count(entries.count())
                first = entries.first.locator('a[download]')
                assert first.get_attribute('href') == entries.first.locator('h3 a').get_attribute('href')
                with page.expect_download() as download:
                    first.click()
                with download.value.path().open('rb') as pdf:
                    assert b'%PDF-' in pdf.read(1024)
            else:
                expect(page.locator('.empty')).to_be_visible()
        for width in (320, 390, 740, 768, 900, 1024, 1440):
            page.set_viewport_size({'width': width, 'height': 800})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (path, width)
        print('Checked layout', path or 'home')
    page.set_viewport_size({'width': 390, 'height': 840})
    page.goto(base)
    page.click('.engraving')
    expect(page.locator('#plate')).to_be_visible()
    page.keyboard.press('Escape')
    page.click('.menu')
    page.click('nav .outline')
    expect(page.locator('#submission')).to_be_visible()

    repo = 'https://github.com/matthewdgreen/journal-of-cryptographic-archaeology'
    issue = repo + '/issues/new?template=article.yml'
    expect(page.locator('#issue')).to_have_attribute('href', issue)
    expect(page.locator('#pull-request a')).to_have_attribute('href', repo + '/fork')
    expect(page.locator('input[type=email]')).to_have_count(0)
    expect(page.locator('.notice')).to_contain_text('Submissions are public')
    requests = []
    page.on('request', lambda req: requests.append(req.url))
    page.fill('#title', 'A letter & a date')
    page.fill('#authors', 'A. Writer')
    page.fill('#discovery', 'A new source for an event in 1955.')
    page.check('[value=yes]')
    page.click('button[type=submit]')
    expect(page.locator('#disclosure')).to_be_focused()
    page.fill('#disclosure', 'AI helped transcribe my notes.')
    page.click('button[type=submit]')
    expect(page.locator('#message')).to_contain_text('AI helped')
    def parameters():
        target = urlsplit(page.get_attribute('#compose', 'href'))
        assert target.geturl().startswith(issue + '&')
        return parse_qs(target.query)

    params = parameters()
    assert params['title'] == ['A letter & a date']
    assert params['authors'] == ['A. Writer']
    assert params['discovery'] == ['A new source for an event in 1955.']
    assert params['disclosure'] == ['AI helped transcribe my notes.']
    assert 'manuscript' not in params
    with page.expect_download() as saved:
        page.click('#save')
    draft = saved.value.path().read_bytes()
    assert json.loads(draft)['entries']['ai'] == 'yes'
    assert not [url for url in requests if not url.startswith('blob:') and url != base + 'assets/seal.svg'], requests
    print('Checked disclosure, issue URL, draft download and no automatic upload')
    page.reload()
    page.set_input_files('#file', dict(name='draft.json', mimeType='application/json', buffer=draft))
    expect(page.locator('#disclosure')).to_have_value('AI helped transcribe my notes.')
    page.check('[value=no]')
    page.fill('#link', 'https://example.org/article.pdf')
    page.click('button[type=submit]')
    assert parameters()['disclosure'] == ['No AI was used.']
    assert parameters()['manuscript'] == ['https://example.org/article.pdf']
    page.click('#edit')
    page.fill('#discovery', 'é' * 3000)
    page.click('button[type=submit]')
    expect(page.locator('#compose')).to_have_attribute('href', issue)
    expect(page.locator('#message')).to_contain_text('https://example.org/article.pdf')
    print('Checked draft restore, manuscript link and long issue fallback')

    legacy = json.loads(draft)
    legacy['format'] = 'jca-1'
    legacy['entries'].update(email='author@example.org', link='https://example.org/private')
    page.reload()
    page.set_input_files('#file', dict(name='draft.json', mimeType='application/json',
                                        buffer=json.dumps(legacy).encode()))
    expect(page.locator('#title')).to_have_value('A letter & a date')
    expect(page.locator('#link')).to_have_value('')
    page.click('button[type=submit]')
    assert params == parameters()
    assert 'example.org' not in page.locator('#message').inner_text()
    print('Checked private contact details and legacy links are excluded')
    browser.close()
assert not errors, errors
