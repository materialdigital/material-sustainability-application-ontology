"""Build standalone Mat.Sus documentation from the five committed pattern sources."""

import argparse
import html
import json
import re
import shutil
from collections import deque
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

import markdown
import rdflib
from rdflib import BNode, Graph, Literal, OWL, RDF, RDFS, SKOS, URIRef
from rdflib.compare import to_canonical_graph

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PMD = 'https://w3id.org/pmd/co/'
OBO = 'http://purl.obolibrary.org/obo/'
LIBRARIES = {
    'cytoscape.js': 'cytoscape@3.30.2/dist/cytoscape.min.js',
    'elk.js': 'elkjs@0.9.3/lib/elk.bundled.js',
    'cytoscape-LICENSE.txt': 'cytoscape@3.30.2/LICENSE',
    'elk-LICENSE.md': 'elkjs@0.9.3/LICENSE.md',
}
AXIOMS = {
    RDFS.subClassOf, RDFS.subPropertyOf, RDFS.domain, RDFS.range,
    OWL.equivalentClass, OWL.equivalentProperty, OWL.disjointWith,
    OWL.inverseOf, OWL.propertyChainAxiom, OWL.disjointUnionOf,
}
DECLARATIONS = {
    OWL.Class, RDFS.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
    OWL.AnnotationProperty, RDF.Property, OWL.NamedIndividual, OWL.Restriction,
}
TERMS = {
    RDF.type: 'type', RDFS.subClassOf: 'subclass of', RDFS.label: 'label',
    URIRef(OBO + 'IAO_0000136'): 'is about',
    URIRef(OBO + 'OBI_0000293'): 'has specified input',
    URIRef(OBO + 'OBI_0000299'): 'has specified output',
    URIRef(OBO + 'OBI_0001938'): 'has value specification',
}
rdflib.NORMALIZE_LITERALS = False


def parse(path):
    # Supplying a file handle also works for Windows mapped drives.
    with path.open('rb') as source:
        return Graph().parse(source=source, publicID=path.as_uri(), format='turtle')


def short(term):
    return re.split(r'[/#]', str(term).rstrip('/'))[-1]


def best(values):
    return next(iter(sorted(values, key=lambda v: (v.language not in ('en', None),
                                                   v.language != 'en', str(v)))), '')


def metadata(term, asserted, ontology):
    if isinstance(term, Literal):
        return {'label': str(term), 'kind': 'Literal', 'term': term.n3(),
                'datatype': str(term.datatype or ''), 'language': term.language or ''}
    if isinstance(term, BNode):
        return {'label': 'Blank node', 'kind': 'Blank node', 'term': term.n3()}
    types = sorted(set(asserted.objects(term, RDF.type)) | set(ontology.objects(term, RDF.type)))
    kind = next((short(t) for t in types if t in DECLARATIONS), 'Resource')
    if kind == 'Resource' and (term, RDF.type, None) in asserted:
        kind = 'Pattern individual'
    labels = list(asserted.objects(term, RDFS.label)) or list(ontology.objects(term, RDFS.label))
    definition = best(ontology.objects(term, SKOS.definition)) or best(
        ontology.objects(term, URIRef(OBO + 'IAO_0000115')))
    return {'label': str(best(labels) or TERMS.get(term, short(term))), 'kind': kind,
            'term': term.n3(), 'iri': str(term), 'identifier': short(term),
            'types': [str(t) for t in types], 'definition': str(definition),
            'comments': sorted(map(str, ontology.objects(term, RDFS.comment)))}


def ontology_neighborhood(seed, ontology, recursive):
    """Follow asserted outgoing axioms and the complete blank-node expressions they reference."""
    pending = deque(seed)
    visited = set()
    triples = set()
    while pending:
        subject = pending.popleft()
        if subject in visited:
            continue
        visited.add(subject)
        terminal = isinstance(subject, URIRef) and subject not in seed and not recursive
        for triple in ontology.triples((subject, None, None)):
            _, predicate, target = triple
            if isinstance(subject, BNode) or predicate == RDF.type and target in DECLARATIONS:
                triples.add(triple)
            elif not terminal and predicate in AXIOMS:
                triples.add(triple)
            else:
                continue
            if isinstance(target, BNode) or (
                predicate in AXIOMS and isinstance(target, URIRef)
                and (recursive or not terminal)
            ):
                pending.append(target)
    return triples


def serialize(asserted, ontology, topics):
    a = set(asserted)
    seeds = {term for triple in a for term in triple if isinstance(term, URIRef)}
    direct = ontology_neighborhood(seeds, ontology, False)
    full = ontology_neighborhood(seeds, ontology, True) | direct
    terms = {term for triple in a | full for term in triple}
    # The two graphs use independent blank-node scopes.
    if any(isinstance(t, BNode) for t in terms):
        assert not ({t for tr in a for t in tr if isinstance(t, BNode)} &
                    {t for tr in full for t in tr if isinstance(t, BNode)})
    ordered = sorted(terms, key=lambda t: t.n3())
    term_ids = {t: f'n{i}' for i, t in enumerate(ordered)}
    triples = sorted(a | full, key=lambda tr: tuple(t.n3() for t in tr))
    expressions = {s for s, _, _ in full if isinstance(s, BNode)}
    nodes = {term_ids[t]: metadata(t, asserted, ontology) for t in ordered}
    edges = []
    for i, triple in enumerate(triples):
        s, p, o = triple
        kind = ('type' if p == RDF.type else 'subclass' if p == RDFS.subClassOf else
                'restriction' if s in expressions or o in expressions else 'property')
        topic_ids = []
        if triple in a:
            for name, regex in topics.items():
                # Pattern IRIs live in the example namespace. Ontology-term matches
                # do not cause a whole class of unrelated records to enter a topic.
                if any(isinstance(t, URIRef) and '/pattern/' in t and
                       re.search(regex, short(t), flags=re.I) for t in (s, o)):
                    topic_ids.append(name)
        edges.append({'id': f'e{i}', 'source': term_ids[s], 'predicate': term_ids[p],
                      'target': term_ids[o], 'asserted': triple in a,
                      'hierarchy': 'direct' if triple in direct else 'full' if triple in full else '',
                      'kind': kind, 'topics': topic_ids})
    reconstructed = {
        tuple(nodes[e[key]]['term'] for key in ('source', 'predicate', 'target'))
        for e in edges if e['asserted']
    }
    assert reconstructed == {tuple(t.n3() for t in triple) for triple in asserted}
    return {'nodes': nodes, 'edges': edges, 'assertedCount': len(a)}


def button(action, label):
    return f'<button type="button" data-action="{action}">{label}</button>'


def controls(graph=False):
    labels = [('in', 'Zoom in'), ('out', 'Zoom out'), ('fit', 'Fit'),
              ('fullscreen', 'Fullscreen')]
    if graph:
        labels += [('svg', 'Export SVG'), ('png', 'Export PNG')]
    return ''.join(button(*item) for item in labels)


def schematic(path, title, topics, aspect):
    graphs = ''.join(
        f'<button type="button" data-topic="{html.escape(topic)}">View {html.escape(topic)} assertions</button>'
        for topic in topics
    )
    return f'''<section class="card schematic">
<h3>{html.escape(title)}</h3>
<div class="controls" role="group" aria-label="Schematic controls">{controls()}{graphs}</div>
<div class="image-viewport" style="--aspect: {aspect}" tabindex="0" aria-label="Schematic. Use arrow keys to pan and plus or minus to zoom.">
<img draggable="false" src="{path}" alt="{html.escape(title, quote=True)}"></div>
</section>'''


def semantic(topics, initial_topic=''):
    options = '<option value="">All assertions</option>' + ''.join(
        f'<option value="{html.escape(key)}">{html.escape(key)}</option>' for key in topics)
    return f'''<section class="card semantic" data-initial-topic="{html.escape(initial_topic, quote=True)}">
<h3>Corresponding source-RDF graph</h3>
<div class="controls" role="group" aria-label="Semantic graph controls">
<label>View <select class="hierarchy"><option value="pattern">Pattern Only</option>
<option value="direct">Direct Parents</option><option value="full">Full Hierarchy</option></select></label>
<label>Topic <select class="topic">{options}</select></label>
{controls(True)}</div>
<p class="graph-status" role="status">Loading graph…</p>
<p class="legend">Solid arrows show asserted properties. Dashed arrows show types.
Blue arrows show ontology axioms. Dotted blue arrows show anonymous class expressions.
Hierarchy views add asserted ontology axioms for the whole pattern.</p>
<div class="graph-host" tabindex="0" aria-label="Semantic graph. Use arrow keys to pan and plus or minus to zoom."></div>
<div class="inspection" role="status">Select a node or relationship to inspect it.</div>
<details class="triple-details"><summary>Browse visible triples as text</summary>
<label>Filter triples <input type="search" class="triple-search"></label>
<div class="triples"></div></details></section>'''


def page(title, content, prefix, graph=False, documentation_url=None):
    scripts = ''
    if graph:
        scripts = ''.join(f'<script defer src="{prefix}vendor/{name}"></script>'
                          for name in LIBRARIES if name.endswith('.js'))
        scripts += f'<script defer src="{prefix}viewer.js"></script>'
    documentation = ''
    if documentation_url:
        href = html.escape(prefix + documentation_url, quote=True)
        documentation = f' &middot; <a href="{href}">Ontology documentation</a>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Mat.Sus</title>
<link rel="stylesheet" href="{prefix}viewer.css">{scripts}</head>
<body><header class="site"><a href="{prefix}index.html">Mat.Sus patterns</a>{documentation}</header>
<main><h1>{html.escape(title)}</h1>{content}</main></body></html>'''


def build_pattern(key, config, ontology, output, documentation_url=None):
    source = ROOT / 'patterns' / key
    dest = output / key
    dest.mkdir(parents=True, exist_ok=True)
    for name in ('diagrams', 'validation'):
        if (source / name).is_dir():
            shutil.copytree(source / name, dest / name, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns('__pycache__'))
    queries = dest / 'validation' / 'queries'
    if queries.is_dir():
        items = ''.join(
            f'<li><a href="{html.escape(path.name, quote=True)}">{html.escape(path.name)}</a></li>'
            for path in sorted(queries.glob('*.sparql'))
        )
        query_index = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(config['title'])} validation queries | Mat.Sus</title></head>
<body><main><h1>{html.escape(config['title'])} validation queries</h1>
<p><a href="../../index.html">Back to the pattern</a></p><ul>{items}</ul></main></body></html>'''
        (queries / 'index.html').write_text(query_index, encoding='utf-8')
    for name in ('shape.ttl', 'shape-data.ttl', 'pattern.md'):
        shutil.copyfile(source / name, dest / name)
    asserted = to_canonical_graph(parse(source / 'shape-data.ttl'))
    data = serialize(asserted, ontology, config.get('topics', {}))
    (dest / 'graph.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    figures = {}
    topic_map = config.get('figures', {})
    for svg in sorted((source / 'diagrams').glob('*.svg')):
        document = ET.parse(svg).getroot()
        title = document.findtext('{http://www.w3.org/2000/svg}title') or svg.stem
        _, _, width, height = map(float, document.attrib['viewBox'].replace(',', ' ').split())
        topics = topic_map.get(svg.name, [])
        if isinstance(topics, str):
            topics = [topics]
        figures[svg.name] = (schematic('diagrams/' + svg.name, title, topics,
                                      width / height), topics)
    integrated = 'topics' in config
    raw = (source / 'pattern.md').read_text(encoding='utf-8')
    raw = re.sub(r'^# .*\n', '', raw, count=1)
    if integrated:
        # Keep figures in the sections where the documentation explains them.
        # Every local semantic panel starts at the corresponding focus topic.
        def inline_pair(match):
            filename = match.group(1)
            if filename not in figures:
                raise ValueError(f'Unlisted figure: {filename}')
            conceptual, _focus = figures[filename]
            return '\n<div class="pattern-pair">\n' + conceptual + '</div>\n'
        raw = re.sub(r'^!\[[^\]]*\]\(diagrams/([^\)]+)\)\s*$',
                     inline_pair, raw, flags=re.M)
    else:
        raw = re.sub(r'^!\[[^\]]*\]\(diagrams/[^)]+\)\s*$', '', raw, flags=re.M)
    raw = re.sub(r'\]\(\.\./([^/]+)/pattern\.md\)', r'](../\1/index.html)', raw)
    guidance = markdown.markdown(raw, extensions=['fenced_code', 'tables', 'toc'])
    links = '<a href="shape-data.ttl">Source Turtle</a> · <a href="shape.ttl">SHACL profile</a>'
    if (source / 'validation').is_dir():
        links += ' · <a href="#reproducible-validation">Validation instructions</a>'
    if integrated:
        # Only one semantic graph per large pattern. JS docks it beneath whichever
        # conceptual figure is selected, instead of rendering many expensive graphs.
        body = (f'<nav class="sources" aria-label="Pattern sources">{links}</nav>'
                f'<article class="integrated-guidance" id="guidance">{guidance}</article>'
                f'{semantic(config.get("topics", {}))}')
    else:
        only_figures = ''.join(item[0] for item in figures.values())
        body = (f'<nav class="sources" aria-label="Pattern sources">{links}</nav>'
                f'<div class="paired"><div class="figures">{only_figures}</div>'
                f'{semantic(config.get("topics", {}))}</div><article id="guidance">{guidance}</article>')
    (dest / 'index.html').write_text(
        page(config['title'], body, '../', True, documentation_url), encoding='utf-8')
    print(f'{key}: {data["assertedCount"]} asserted triples, {len(data["edges"])} graph records')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--closure', type=Path, required=True, help='Catalog-resolved ROBOT merge in Turtle')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--documentation-url',
                        help='Optional documentation URL relative to the viewer root, e.g. ../doc/')
    parser.add_argument('--pilot', action='store_true', help='Build disposition assessment and P1 first')
    args = parser.parse_args()
    closure = parse(args.closure.resolve())
    expected = {URIRef(PMD + 'PMD_0200004'), URIRef(OBO + 'OBI_0302888'),
                URIRef('https://w3id.org/pmd/matsus/MATSUS_0000094')}
    if any((term, RDF.type, OWL.Class) not in closure for term in expected):
        parser.error('Use the catalog-resolved Mat.Sus development ontology with PMDco and OBI imports.')
    patterns = json.loads((HERE / 'patterns.json').read_text(encoding='utf-8'))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name in ('viewer.js', 'viewer.css'):
        shutil.copyfile(HERE / name, output / name)
    vendor = output / 'vendor'
    vendor.mkdir(exist_ok=True)
    for name, package in LIBRARIES.items():
        target = vendor / name
        if not target.exists():
            with urlopen('https://cdn.jsdelivr.net/npm/' + package, timeout=30) as response:
                target.write_bytes(response.read())
    if args.pilot:
        patterns = {k: patterns[k] for k in ('bb-end-of-use-assessment', 'component-end-of-use-provenance')}
    for key, config in patterns.items():
        build_pattern(key, config, closure, output, args.documentation_url)
    links = ''.join(
        f'<li><a href="{key}/index.html">{html.escape(config["title"])}</a></li>'
        for key, config in patterns.items()
    )
    (output / 'index.html').write_text(page('Modelling patterns',
        f'<p>Explore conceptual schematics and their source RDF.</p><ul>{links}</ul>',
        '', documentation_url=args.documentation_url), encoding='utf-8')


if __name__ == '__main__':
    main()
