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
        expect(page.locator('nav a[href="archive.html"]')).to_have_count(1)
        if path == 'archive.html':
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

    # Exercise both modes without modifying the deployed configuration.
    def config(address):
        page.unroute('**/config.js')
        page.route('**/config.js', lambda route: route.fulfill(
            content_type='text/javascript', body='const editorialEmail = ' + json.dumps(address)))
        page.reload()

    config('')
    requests = []
    page.on('request', lambda req: requests.append(req.url))
    page.fill('#title', 'A letter & a date')
    page.fill('#authors', 'A. Writer')
    page.fill('#email', 'author@example.org')
    page.fill('#discovery', 'A new source for an event in 1955.')
    page.check('[value=yes]')
    page.click('button[type=submit]')
    expect(page.locator('#disclosure')).to_be_focused()
    page.fill('#disclosure', 'AI helped transcribe my notes.')
    page.click('button[type=submit]')
    expect(page.locator('#message')).to_contain_text('AI helped')
    expect(page.locator('#compose')).to_be_hidden()
    with page.expect_download() as saved:
        page.click('#save')
    draft = saved.value.path().read_bytes()
    assert json.loads(draft)['entries']['ai'] == 'yes'
    assert not [url for url in requests if not url.startswith('blob:') and url != base + 'assets/seal.svg'], requests
    print('Checked required disclosure, draft-only review and download')
    config('editor@example.org')
    page.set_input_files('#file', dict(name='draft.json', mimeType='application/json', buffer=draft))
    expect(page.locator('#disclosure')).to_have_value('AI helped transcribe my notes.')
    page.click('button[type=submit]')
    url = urlsplit(page.get_attribute('#compose', 'href'))
    assert url.scheme == 'mailto' and url.path == 'editor@example.org'
    params = parse_qs(url.query)
    assert 'A letter & a date' in params['subject'][0]
    assert 'AI helped' in params['body'][0]
    page.click('#edit')
    page.check('[value=no]')
    page.fill('#link', 'https://example.org/article')
    page.fill('#discovery', 'Long summary. ' * 180)
    page.click('button[type=submit]')
    expect(page.locator('#compose')).to_be_hidden()
    expect(page.locator('#message')).to_contain_text('No AI was used.')
    expect(page.locator('#message')).to_contain_text('https://example.org/article')
    print('Checked restore, email handoff, no AI and long message fallback')
    browser.close()
assert not errors, errors
