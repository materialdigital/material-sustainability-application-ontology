"""Exercise the preview in an installed Chromium browser (requires Playwright)."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from playwright.sync_api import expect, sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check_page(browser, url, folder, output):
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, accept_downloads=True)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url + '/patterns/' + folder.name + '/index.html')
    for href in set(page.locator('a[href]').evaluate_all('(links) => links.map(a => a.href)')):
        if not href.startswith(url + '/'):
            continue
        parsed = urlsplit(href)
        if parsed.path == urlsplit(page.url).path and parsed.fragment:
            assert page.evaluate('(id) => Boolean(document.getElementById(id))', unquote(parsed.fragment)), href
        else:
            assert page.request.get(href).ok, href
    status = page.locator('.graph-status')
    data = json.loads((folder / 'graph.json').read_text(encoding='utf-8'))
    count = data['assertedCount']
    expect(status).to_have_text(f'{count} of {count} asserted triples · 0 ontology triples',
                                timeout=60000)
    graph = page.locator('.semantic')
    select = page.locator('.hierarchy')
    for mode in ('direct', 'full', 'pattern'):
        select.select_option(mode)
        total = sum(1 for edge in data['edges']
                    if edge['hierarchy'] and (mode == 'full' or mode == edge['hierarchy']))
        expect(status).to_have_text(f'{count} of {count} asserted triples · {total} ontology triples',
                                    timeout=60000)
    page.locator('.triple-details summary').click()
    expect(page.locator('.triples button')).to_have_count(count)
    page.locator('.triples button').first.click()
    expect(page.locator('.triple-details output')).to_contain_text('Asserted in pattern')
    page.locator('.triple-details summary').click()

    graph.get_by_role('button', name='Zoom in').click()
    graph.get_by_role('button', name='Fit', exact=True).click()
    host = page.locator('.graph-host')
    host.scroll_into_view_if_needed()
    host.hover()
    zoom = host.evaluate('(el) => el._cyreg.cy.zoom()')
    page.mouse.wheel(0, -95)
    page.wait_for_function('(before) => document.querySelector(".graph-host")._cyreg.cy.zoom() > before', arg=zoom)
    graph.get_by_role('button', name='Fit', exact=True).click()
    host.focus()
    pan = host.evaluate('(el) => el._cyreg.cy.pan().x')
    host.press('ArrowRight')
    assert host.evaluate('(el) => el._cyreg.cy.pan().x') < pan
    graph.get_by_role('button', name='Fit', exact=True).click()
    host.scroll_into_view_if_needed()
    points = host.evaluate('''el => {
        const cy = el._cyreg.cy;
        const r = el.getBoundingClientRect();
        const node = cy.nodes().filter(n => {
            const p = n.renderedPosition();
            return p.x > 40 && p.y > 40 && p.x < r.width - 65 && p.y < r.height - 65;
        }).first();
        return {id: node.id(), pos: node.position(), rendered: node.renderedPosition()};
    }''')
    box = host.bounding_box()
    x, y = box['x'] + points['rendered']['x'], box['y'] + points['rendered']['y']
    page.mouse.click(x, y)
    assert 'Select a node' not in page.locator('.semantic > .inspection').inner_text()
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 28, y + 22, steps=5)
    page.mouse.up()
    assert host.evaluate('(el, id) => el._cyreg.cy.getElementById(id).position()', points['id']) != points['pos']
    graph.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('semantic')")
    page.evaluate('document.exitFullscreen()')
    for fmt, signature in [('SVG', b'<svg'), ('PNG', b'\x89PNG')]:
        with page.expect_download(timeout=60000) as result:
            graph.get_by_role('button', name=f'Export {fmt}').click()
        content = result.value.path().read_bytes()
        assert signature in content[:1024], fmt
        if fmt == 'SVG':
            svg = ElementTree.fromstring(content)
            edges = svg.findall('{http://www.w3.org/2000/svg}path')
            assert len(edges) == count
            assert all('NaN' not in edge.attrib['d'] for edge in edges)

    for index, figure in enumerate(page.locator('.schematic').all()):
        image = figure.locator('img')
        page.wait_for_function('(n) => n.naturalWidth > 0', arg=image.element_handle())
        figure.get_by_role('button', name='Fit', exact=True).click()
        original = image.evaluate('(n) => n.style.transform')
        figure.get_by_role('button', name='Zoom in').click()
        zoomed = image.evaluate('(n) => n.style.transform')
        assert original != zoomed
        viewport = figure.locator('.image-viewport')
        viewport.scroll_into_view_if_needed()
        box = viewport.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 38, y + 19, steps=4)
        page.mouse.up()
        assert image.evaluate('(n) => n.style.transform') != zoomed
        viewport.hover()
        before_wheel = image.evaluate('(n) => n.style.transform')
        page.mouse.wheel(0, -100)
        page.wait_for_function('(args) => args[0].style.transform !== args[1]',
                               arg=[image.element_handle(), before_wheel])
        figure.get_by_role('button', name='Fit', exact=True).click()
        if output:
            viewport.screenshot(path=output / f'{folder.name}-{index}.png')
        for link in figure.locator('[data-topic]').all():
            link.click()
            topic = page.locator('.topic').input_value()
            subset = sum(1 for e in data['edges'] if topic in e['topics'])
            assert topic and 0 < subset < count
            expect(status).to_have_text(f'{subset} of {count} asserted triples · 0 ontology triples',
                                        timeout=60000)
    page.locator('.schematic').first.get_by_role('button', name='Fullscreen').click()
    page.wait_for_function("document.fullscreenElement?.classList.contains('schematic')")
    page.evaluate('document.exitFullscreen()')
    if page.locator('.paired').count():
        figures = page.locator('.figures')
        assert graph.bounding_box()['x'] > figures.bounding_box()['x']
        page.set_viewport_size({'width': 390, 'height': 850})
        assert graph.bounding_box()['y'] >= figures.bounding_box()['y'] + figures.bounding_box()['height']
    assert not errors, errors
    print(f'PASS {folder.name}')
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('--chromium', type=Path, help='Use an installed Chromium executable')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=args.site)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=args.chromium)
                for folder in sorted((args.site / 'patterns').iterdir()):
                    check_page(browser, url, folder, args.screenshots)
        finally:
            server.shutdown()


if __name__ == '__main__':
    main()
