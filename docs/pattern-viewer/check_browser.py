"""Browser smoke check for Mat.Sus section-linked conceptual/semantic views."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect, sync_playwright

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check_page(browser, url, folder, shots=None):
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, accept_downloads=True)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url + '/patterns/' + folder.name + '/index.html')
    data = json.loads((folder / 'graph.json').read_text(encoding='utf-8'))
    edges, total = data['edges'], data['assertedCount']
    graph = page.locator('.semantic')
    expect(graph).to_have_count(1)
    figures = page.locator('.schematic')
    if page.locator('.integrated-guidance').count():
        expect(page.locator('.pattern-pair')).to_have_count(figures.count())
        assert figures.count() >= 2
        assert graph.evaluate('(el) => el.parentElement.classList.contains("pattern-pair")')
    else:
        assert figures.count() == 1
    status, topic = graph.locator('.graph-status'), graph.locator('.topic')
    selected = topic.input_value()
    subset = sum(e['asserted'] and (not selected or selected in e['topics']) for e in edges)
    expect(status).to_have_text(f'{subset} of {total} asserted triples · 0 ontology triples', timeout=60000)
    graph.locator('.triple-details summary').click()
    expect(graph.locator('.triples button')).to_have_count(subset, timeout=60000)
    graph.locator('.triple-details summary').click()
    for mode in ('direct', 'full', 'pattern'):
        graph.locator('.hierarchy').select_option(mode)
        expect(status).to_contain_text(f'{subset} of {total} asserted triples', timeout=60000)
    topic.select_option('')
    expect(status).to_have_text(f'{total} of {total} asserted triples · 0 ontology triples', timeout=60000)
    for fig in figures.all():
        for button in fig.locator('[data-topic]').all():
            name = button.get_attribute('data-topic')
            button.click()
            n = sum(e['asserted'] and name in e['topics'] for e in edges)
            expect(status).to_have_text(f'{n} of {total} asserted triples · 0 ontology triples', timeout=60000)
            assert graph.evaluate('(el) => el.parentElement.classList.contains("pattern-pair")')
    if folder.name == 'component-end-of-use-provenance':
        focus, about, typ = 'Assessment and recommendation', 'http://purl.obolibrary.org/obo/IAO_0000136', 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type'
        for entity in ('housingConditionResult', 'gearConditionResult'):
            relevant = [e for e in edges if e['asserted'] and focus in e['topics']
                        and data['nodes'][e['source']]['iri'].endswith('/' + entity)]
            assert any(data['nodes'][e['predicate']]['iri'] == about for e in relevant), entity
            assert any(data['nodes'][e['predicate']]['iri'] == typ for e in relevant), entity
    graph.get_by_role('button', name='Zoom in').click()
    graph.get_by_role('button', name='Fit', exact=True).click()
    host = graph.locator('.graph-host')
    host.scroll_into_view_if_needed()
    host.hover()
    z = host.evaluate('(n) => n._cyreg.cy.zoom()')
    page.mouse.wheel(0, -100)
    page.wait_for_function('(old) => document.querySelector(".graph-host")._cyreg.cy.zoom() > old', arg=z)
    graph.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('semantic')")
    page.evaluate('document.exitFullscreen()')
    for kind, signature in [('SVG', b'<svg'), ('PNG', b'\x89PNG')]:
        with page.expect_download(timeout=60000) as event:
            graph.get_by_role('button', name=f'Export {kind}').click()
        assert signature in event.value.path().read_bytes()[:1024], kind
    first = figures.first
    first.get_by_role('button', name='Zoom in').click()
    first.get_by_role('button', name='Fit', exact=True).click()
    first.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('schematic')")
    page.evaluate('document.exitFullscreen()')
    if shots:
        first.screenshot(path=shots / f'{folder.name}.png')
    if page.locator('.paired').count():
        page.set_viewport_size({'width': 390, 'height': 850})
        assert graph.bounding_box()['y'] >= figures.first.bounding_box()['y']
    assert not errors, errors
    print('PASS', folder.name, 'figures', figures.count())
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('--chromium', type=Path)
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=args.site.resolve())) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=args.chromium)
                for folder in sorted((args.site / 'patterns').iterdir()):
                    check_page(browser, url, folder, args.screenshots)
                browser.close()
        finally:
            server.shutdown()

if __name__ == '__main__':
    main()
