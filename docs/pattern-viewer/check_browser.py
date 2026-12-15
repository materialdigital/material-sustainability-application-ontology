"""Browser regression checks for Mat.Sus section-linked conceptual/semantic views.

This combines the topic/docking coverage from commit 1cefdaf with the
regression checks removed from a5ff03b. Requires Playwright and Chromium.
"""

import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from playwright.sync_api import expect, sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check_internal_resources(page, site_url):
    resources = set(page.locator('[href], [src]').evaluate_all('''elements => elements.flatMap(el =>
        ['href', 'src'].map(name => el[name]).filter(Boolean))'''))
    for href in resources:
        if not href.startswith(site_url + '/'):
            continue
        parsed = urlsplit(href)
        if parsed.path == urlsplit(page.url).path and parsed.fragment:
            assert page.evaluate('(id) => Boolean(document.getElementById(id))',
                                 unquote(parsed.fragment)), href
        else:
            assert page.request.get(href).ok, href


def check_page(browser, url, folder, shots=None):
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, accept_downloads=True)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url + '/patterns/' + folder.name + '/index.html')

    # Check links, stylesheets, scripts, images and same-page fragments.
    check_internal_resources(page, url)

    data = json.loads((folder / 'graph.json').read_text(encoding='utf-8'))
    edges, total = data['edges'], data['assertedCount']
    graph = page.locator('.semantic')
    expect(graph).to_have_count(1)
    figures = page.locator('.schematic')
    integrated = page.locator('.integrated-guidance').count() > 0
    if integrated:
        expect(page.locator('.pattern-pair')).to_have_count(figures.count())
        assert figures.count() >= 2
        assert graph.evaluate('(el) => el.parentElement.classList.contains("pattern-pair")')
    else:
        assert figures.count() == 1

    status, topic = graph.locator('.graph-status'), graph.locator('.topic')
    selected = topic.input_value()
    subset = sum(e['asserted'] and (not selected or selected in e['topics']) for e in edges)
    expect(status).to_have_text(f'{subset} of {total} asserted triples · 0 ontology triples',
                                timeout=60000)
    graph.locator('.triple-details summary').click()
    expect(graph.locator('.triples button')).to_have_count(subset, timeout=60000)
    graph.locator('.triple-details summary').click()
    for mode in ('direct', 'full', 'pattern'):
        graph.locator('.hierarchy').select_option(mode)
        expect(status).to_contain_text(f'{subset} of {total} asserted triples', timeout=60000)

    # Restore exact hierarchy counts, triple-list inspection in All assertions.
    topic.select_option('')
    for mode in ('direct', 'full', 'pattern'):
        graph.locator('.hierarchy').select_option(mode)
        hierarchy_count = sum(1 for edge in edges if edge['hierarchy'] and
                              (mode == 'full' or mode == edge['hierarchy']))
        expect(status).to_have_text(
            f'{total} of {total} asserted triples · {hierarchy_count} ontology triples',
            timeout=60000)
    details = graph.locator('.triple-details')
    details.locator('summary').click()
    expect(graph.locator('.triples button')).to_have_count(total, timeout=60000)
    if total:
        graph.locator('.triples button').first.click()
        expect(details.locator('output')).to_contain_text('Asserted in pattern')
    details.locator('summary').click()

    # Keep the new per-diagram topic and semantic docking tests.
    for fig in figures.all():
        for button in fig.locator('[data-topic]').all():
            name = button.get_attribute('data-topic')
            button.click()
            n = sum(e['asserted'] and name in e['topics'] for e in edges)
            expect(status).to_have_text(f'{n} of {total} asserted triples · 0 ontology triples',
                                        timeout=60000)
            assert graph.evaluate('(el) => el.parentElement.classList.contains("pattern-pair")')
    if folder.name == 'component-end-of-use-provenance':
        focus = 'Assessment and recommendation'
        about = 'http://purl.obolibrary.org/obo/IAO_0000136'
        typ = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type'
        for entity in ('housingConditionResult', 'gearConditionResult'):
            relevant = [e for e in edges if e['asserted'] and focus in e['topics']
                        and data['nodes'][e['source']]['iri'].endswith('/' + entity)]
            assert any(data['nodes'][e['predicate']]['iri'] == about for e in relevant), entity
            assert any(data['nodes'][e['predicate']]['iri'] == typ for e in relevant), entity

    # Reset to a stable full-assertion view before interaction and export checks.
    topic.select_option('')
    expect(status).to_have_text(f'{total} of {total} asserted triples · 0 ontology triples',
                                timeout=60000)
    graph.get_by_role('button', name='Zoom in').click()
    graph.get_by_role('button', name='Fit', exact=True).click()
    host = graph.locator('.graph-host')
    host.scroll_into_view_if_needed()
    host.hover()
    z = host.evaluate('(n) => n._cyreg.cy.zoom()')
    page.mouse.wheel(0, -100)
    page.wait_for_function('(args) => args[0]._cyreg.cy.zoom() > args[1]',
                           arg=[host.element_handle(), z])
    graph.get_by_role('button', name='Fit', exact=True).click()

    # Restore keyboard panning, node selection and dragging.
    host.focus()
    pan = host.evaluate('(el) => el._cyreg.cy.pan().x')
    host.press('ArrowRight')
    assert host.evaluate('(el) => el._cyreg.cy.pan().x') < pan
    graph.get_by_role('button', name='Fit', exact=True).click()
    host.scroll_into_view_if_needed()
    point = host.evaluate('''el => {
        const cy = el._cyreg.cy;
        const r = el.getBoundingClientRect();
        const node = cy.nodes().filter(n => {
            const p = n.renderedPosition();
            return p.x > 40 && p.y > 40 && p.x < r.width - 65 && p.y < r.height - 65;
        }).first();
        if (!node.length) return null;
        return {id: node.id(), pos: node.position(), rendered: node.renderedPosition()};
    }''')
    assert point is not None, f'No visible node to test in {folder.name}'
    box = host.bounding_box()
    x, y = box['x'] + point['rendered']['x'], box['y'] + point['rendered']['y']
    page.mouse.click(x, y)
    assert 'Select a node' not in graph.locator('.inspection').first.inner_text()
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 28, y + 22, steps=5)
    page.mouse.up()
    assert host.evaluate('(el, id) => el._cyreg.cy.getElementById(id).position()',
                         point['id']) != point['pos']

    graph.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('semantic')")
    page.evaluate('document.exitFullscreen()')

    # Restore complete SVG edge count and finite-path checks, alongside PNG signature.
    for kind, signature in [('SVG', b'<svg'), ('PNG', b'\x89PNG')]:
        with page.expect_download(timeout=60000) as event:
            graph.get_by_role('button', name=f'Export {kind}').click()
        content = event.value.path().read_bytes()
        assert signature in content[:1024], kind
        if kind == 'SVG':
            svg = ElementTree.fromstring(content)
            paths = svg.findall('{http://www.w3.org/2000/svg}path')
            assert len(paths) == total, (folder.name, len(paths), total)
            assert all('NaN' not in path.attrib['d'] for path in paths)

    # Restore pan/zoom/wheel checks for EVERY schematic, not just the first.
    for index, figure in enumerate(figures.all()):
        image = figure.locator('img')
        page.wait_for_function('(img) => img.naturalWidth > 0', arg=image.element_handle())
        figure.get_by_role('button', name='Fit', exact=True).click()
        original = image.evaluate('(img) => img.style.transform')
        figure.get_by_role('button', name='Zoom in').click()
        zoomed = image.evaluate('(img) => img.style.transform')
        assert original != zoomed
        viewport = figure.locator('.image-viewport')
        viewport.scroll_into_view_if_needed()
        box = viewport.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 38, y + 19, steps=4)
        page.mouse.up()
        assert image.evaluate('(img) => img.style.transform') != zoomed
        viewport.hover()
        before_wheel = image.evaluate('(img) => img.style.transform')
        page.mouse.wheel(0, -100)
        page.wait_for_function('(args) => args[0].style.transform !== args[1]',
                               arg=[image.element_handle(), before_wheel])
        figure.get_by_role('button', name='Fit', exact=True).click()
        if shots:
            viewport.screenshot(path=shots / f'{folder.name}-{index}.png')

    figures.first.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('schematic')")
    page.evaluate('document.exitFullscreen()')

    # Adapt original desktop/mobile layout tests to the new integrated docking.
    if integrated:
        assert graph.evaluate('(el) => el.parentElement.classList.contains("pattern-pair")')
        pair_figure = graph.locator('xpath=..').locator('.schematic')
        assert graph.bounding_box()['y'] >= (
            pair_figure.bounding_box()['y'] + pair_figure.bounding_box()['height'] - 3)
        page.set_viewport_size({'width': 390, 'height': 850})
        assert graph.bounding_box()['y'] >= (
            pair_figure.bounding_box()['y'] + pair_figure.bounding_box()['height'] - 3)
    elif page.locator('.paired').count():
        figure_column = page.locator('.figures')
        assert graph.bounding_box()['x'] > figure_column.bounding_box()['x']
        page.set_viewport_size({'width': 390, 'height': 850})
        assert graph.bounding_box()['y'] >= (
            figure_column.bounding_box()['y'] + figure_column.bounding_box()['height'] - 3)

    assert not errors, errors
    print('PASS', folder.name, 'figures', figures.count())
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('--chromium', type=Path)
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    manifest = json.loads((Path(__file__).parent / 'patterns.json').read_text(encoding='utf-8'))
    patterns = args.site / 'patterns'
    expected = set(manifest)
    actual = {path.name for path in patterns.iterdir()
              if path.is_dir() and (path / 'index.html').is_file()}
    assert actual == expected, f'Pattern page mismatch: expected {sorted(expected)}, found {sorted(actual)}'
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0),
                             partial(QuietHandler, directory=args.site.resolve())) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=args.chromium)
                landing = browser.new_page()
                landing.goto(url + '/patterns/index.html')
                check_internal_resources(landing, url)
                hrefs = set(landing.locator('a[href]').evaluate_all('(links) => links.map(a => a.href)'))
                expected_hrefs = {f'{url}/patterns/{name}/index.html' for name in expected}
                assert expected_hrefs <= hrefs, sorted(expected_hrefs - hrefs)
                landing.close()
                for name in sorted(expected):
                    check_page(browser, url, patterns / name, args.screenshots)
                browser.close()
        finally:
            server.shutdown()


if __name__ == '__main__':
    main()
