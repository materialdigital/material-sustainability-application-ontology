# Mat.Sus pattern documentation preview

The preview builds five static pages from the repository’s Markdown, original SVG files,
`shape-data.ttl`, and a Turtle export of the catalog-resolved development ontology.
Each page links its example Turtle and its separate SHACL profile.

## Build and serve locally

Use Python 3 and ROBOT 1.9.10. From the repository root, run:

```shell
python -m pip install -r docs/pattern-viewer/requirements.txt
robot merge --input src/ontology/matsus-edit.owl --catalog src/ontology/catalog-v001.xml --output matsus-preview-closure.ttl
python docs/pattern-viewer/build.py --closure matsus-preview-closure.ttl --output pattern-preview
python -m http.server 8765 --bind 127.0.0.1 --directory pattern-preview
```

Open [the preview](http://127.0.0.1:8765/). Use a temporary directory for both
generated paths if working in a clean checkout. Add `--pilot` and use a separate
output directory to build just the assessment and gearbox pages. The build
downloads the two version-pinned browser libraries and their license notices
from jsDelivr on first use.
The generated site serves them locally.

For browser verification, install Playwright and its Chromium browser, then run:

```shell
python -m pip install playwright==1.55.0
python -m playwright install chromium
python docs/pattern-viewer/check_browser.py pattern-preview
```

The checker also accepts `--chromium PATH` for an installed Chrome executable and
`--screenshots DIRECTORY` to save each rendered schematic.

## Graph coverage and navigation

- **Pattern Only** starts with all asserted triples, including metadata, type
  assertions, literal values and blank nodes where present. The builder checks
  that the serialized asserted triples reconstruct the complete source graph.
- **Direct Parents** adds one step of relevant asserted class and property
  axioms and expands their anonymous expressions. **Full Hierarchy** follows
  those outgoing axioms recursively. Both use the committed Mat.Sus catalog
  including the PMDco 3.1.2 and OBI modules. Definitions and property types come
  from the same closure. Displayed ontology statements are asserted axioms.
  The viewer does not materialize reasoner entailments or treat SHACL as OWL.
- Integrated pages now keep each conceptual diagram within its documentation section. A single semantic graph docks beneath the selected diagram, with its matching topic activated; switch to All assertions for the complete graph.
- Integrated pages have topic filters. Each topic exposes the triples touching
  the named example resources selected in [patterns.json](patterns.json).
  Choose **All assertions** for complete coverage. Hierarchy modes cover the
  whole pattern regardless of the topic. The visible count and searchable
  triple list report the records in the current view.
- Click a node or edge to inspect it. The triple list also supports keyboard
  access and shows full RDF terms. In either canvas, arrow keys pan, plus and
  minus zoom, and zero fits the view. Press Escape to exit fullscreen.

## PMDco reuse and licenses

MaterialDigital’s [PMDco patterns](https://github.com/materialdigital/core-ontology/blob/450ec23678f8c692ff7489920e355644593ca871/docs/patterns.md)
use an `@Graphviz_renderer` hook to feed three hierarchy views into a browser viewer.
Mat.Sus adapts the [Cytoscape/ELK code from build_all.py](https://github.com/materialdigital/core-ontology/blob/450ec23678f8c692ff7489920e355644593ca871/docs/docs_HTML/scripts/build_all.py),
including layered layout, measured edge labels, preset Cytoscape coordinates,
parallel edges and export controls. PMDco's
[CC BY 4.0 license](https://github.com/materialdigital/core-ontology/blob/450ec23678f8c692ff7489920e355644593ca871/LICENSE.txt)
covers the adapted code. The Mat.Sus exporter works from RDF terms and traverses
local ontology axioms directly. PMDco’s document builder and DOT conversion
were evaluated and the viewer code was adapted independently of that build pipeline.

The browser dependencies match the inspected PMDco source:
[Cytoscape.js 3.30.2](https://github.com/cytoscape/cytoscape.js) (MIT),
[ELK.js 0.9.3](https://github.com/kieler/elkjs) (EPL-2.0).
The upstream SVG plug-in ships [GPL-3.0 license terms](https://cdn.jsdelivr.net/npm/cytoscape-svg@0.4.0/LICENSE).
This preview exports SVG from Cytoscape's rendered geometry with a local exporter.

## Proposed GitHub Pages integration

The existing `.github/workflows/docs.yml` builds versioned WIDOCO
documentation and deploys `_site` to `gh-pages`. After review, add the
catalog merge and static generator to that workflow, placing its output under
`_site/${VERSION}/patterns/` next to `doc/` and linking to it from the version
landing page. Run the browser check on the generated artifact before the publish
job. The preview itself runs from a local HTTP server.
