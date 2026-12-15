/* Layout and Cytoscape presentation adapted from MaterialDigital PMDco,
 * docs/docs_HTML/scripts/build_all.py at 450ec23678f8c692ff7489920e355644593ca871
 * (CC BY 4.0). Mat.Sus adapts it to exact RDF records, topic filters and
 * keyboard-readable triple inspection. See README.md for attribution.
 */
'use strict';

const canvas = document.createElement('canvas').getContext('2d');
const styles = [
  { selector: 'node', style: {
    shape: 'round-rectangle', 'background-color': '#eaf5ff', 'border-color': '#0284c7',
    'border-width': 1.25, color: '#17223a', label: 'data(label)', width: 'data(w)',
    height: 'data(h)', 'text-wrap': 'wrap', 'text-max-width': 'data(textWidth)',
    'text-valign': 'center', 'text-halign': 'center', 'font-size': 11, 'font-weight': 600
  }},
  { selector: 'node.class', style: { 'background-color': '#e9eefa', 'border-color': '#426aa0' }},
  { selector: 'node.literal', style: { 'background-color': '#f3e6fc', 'border-color': '#870CFB' }},
  { selector: 'node.blank', style: { 'background-color': '#fff', 'border-style': 'dotted' }},
  { selector: 'edge', style: {
    'curve-style': 'taxi', 'taxi-direction': 'vertical', 'taxi-turn': '50%',
    width: 1, 'line-color': '#536477', 'target-arrow-color': '#536477',
    'target-arrow-shape': 'triangle', 'arrow-scale': 0.65, label: 'data(label)',
    'font-size': 9, color: '#304158', 'text-background-color': '#fff',
    'text-background-opacity': 1, 'text-background-padding': 2,
    'text-background-shape': 'roundrectangle'
  }},
  { selector: 'edge.multi', style: { 'curve-style': 'bezier', 'control-point-step-size': 45 }},
  { selector: 'edge.type', style: { 'line-style': 'dashed' }},
  { selector: 'edge.axiom', style: {
    color: '#265caa', 'line-color': '#477bc2', 'target-arrow-color': '#477bc2'
  }},
  { selector: 'edge.restriction', style: { 'line-style': 'dotted' }},
  { selector: 'node:selected', style: { 'border-width': 3, 'border-color': '#870CFB' }},
  { selector: 'edge:selected', style: { width: 3, 'line-color': '#870CFB', 'target-arrow-color': '#870CFB' }}
];

function measure(text, font) {
  canvas.font = font + ' system-ui, sans-serif';
  return canvas.measureText(text).width;
}

// PMDco reserves label space during layering and uses Cytoscape's preset
// positions afterwards. Native edge labels move with dragged nodes.
function layeredPositions(nodes, edges, labels) {
  return new ELK().layout({
    id: 'root',
    layoutOptions: {
      'elk.algorithm': 'layered', 'elk.direction': 'UP', 'elk.edgeRouting': 'ORTHOGONAL',
      'elk.layered.nodePlacement.strategy': 'BRANDES_KOEPF',
      'elk.layered.nodePlacement.favorStraightEdges': 'true',
      'elk.layered.spacing.nodeNodeBetweenLayers': '52',
      'elk.spacing.nodeNode': '28', 'elk.spacing.edgeNode': '18',
      'elk.spacing.edgeLabel': '6', 'elk.layered.spacing.edgeEdgeBetweenLayers': '10'
    },
    children: nodes.map(n => ({id: n.data.id, width: n.data.w, height: n.data.h})),
    edges: edges.map(e => ({
      id: e.id, sources: [e.source], targets: [e.target],
      labels: labels && e.kind !== 'type' ? [{
        id: e.id + '-label', text: e.label, width: measure(e.label, '9px') + 12, height: 17
      }] : []
    }))
  }).then(result => new Map(result.children.map(n => [n.id, {
    x: n.x + n.width / 2, y: n.y + n.height / 2
  }])));
}

function fullscreen(card) {
  const transition = document.fullscreenElement ? document.exitFullscreen() : card.requestFullscreen();
  transition.catch(error => {
    const notice = card.querySelector('[role="status"]') || card.querySelector('h3');
    notice.textContent = 'Fullscreen unavailable. ' + error.message;
  });
}

function keyboard(event, zoom, pan, fit) {
  const steps = { ArrowUp: [0, 35], ArrowDown: [0, -35],
    ArrowLeft: [35, 0], ArrowRight: [-35, 0] };
  if (steps[event.key]) pan(...steps[event.key]);
  else if (event.key === '+' || event.key === '=') zoom(1.25);
  else if (event.key === '-') zoom(0.8);
  else if (event.key === '0') fit();
  else return;
  event.preventDefault();
}

function schematic(card) {
  const viewport = card.querySelector('.image-viewport');
  const img = viewport.querySelector('img');
  let x = 0, y = 0, scale = 1, width = 0, drag;
  const update = () => {
    img.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + scale + ')';
  };
  function fit() {
    if (!img.naturalWidth || !viewport.clientWidth) return;
    width = Math.min(viewport.clientWidth, img.naturalWidth);
    img.style.width = width + 'px';
    const height = width * img.naturalHeight / img.naturalWidth;
    scale = Math.min(1, viewport.clientHeight / height);
    x = (viewport.clientWidth - width * scale) / 2;
    y = (viewport.clientHeight - height * scale) / 2;
    update();
  }
  function zoom(factor, cx = viewport.clientWidth / 2, cy = viewport.clientHeight / 2) {
    const next = Math.max(0.15, Math.min(8, scale * factor));
    x = cx - (cx - x) * next / scale;
    y = cy - (cy - y) * next / scale;
    scale = next;
    update();
  }
  function pan(dx, dy) { x += dx; y += dy; update(); }
  img.addEventListener('load', fit);
  new ResizeObserver(fit).observe(viewport);
  viewport.addEventListener('wheel', e => {
    e.preventDefault();
    const rect = viewport.getBoundingClientRect();
    zoom(e.deltaY < 0 ? 1.12 : 0.89, e.clientX - rect.left, e.clientY - rect.top);
  }, {passive: false});
  viewport.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    drag = [e.clientX, e.clientY];
    viewport.setPointerCapture(e.pointerId);
  });
  viewport.addEventListener('pointermove', e => {
    if (!drag) return;
    pan(e.clientX - drag[0], e.clientY - drag[1]);
    drag = [e.clientX, e.clientY];
  });
  viewport.addEventListener('lostpointercapture', () => { drag = null; });
  viewport.addEventListener('keydown', e => keyboard(e, zoom, pan, fit));
  card.querySelectorAll('[data-action]').forEach(button => button.onclick = () => ({
    in: () => zoom(1.25), out: () => zoom(0.8), fit, fullscreen: () => fullscreen(card)
  })[button.dataset.action]());
}

function download(content, filename, mime) {
  const link = document.createElement('a');
  const url = URL.createObjectURL(new Blob([content], {type: mime}));
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function svgExport(cy) {
  const ns = 'http://www.w3.org/2000/svg';
  function element(name, attrs, value) {
    const item = document.createElementNS(ns, name);
    for (const [key, val] of Object.entries(attrs)) item.setAttribute(key, val);
    if (value !== undefined) item.textContent = value;
    return item;
  }
  const bounds = cy.elements().boundingBox();
  const svg = element('svg', {
    viewBox: [bounds.x1 - 24, bounds.y1 - 24, bounds.w + 48, bounds.h + 48].join(' '),
    width: bounds.w + 48, height: bounds.h + 48
  });
  svg.append(element('title', {}, document.querySelector('main h1').textContent));
  svg.append(element('rect', {x: bounds.x1 - 24, y: bounds.y1 - 24,
    width: bounds.w + 48, height: bounds.h + 48, fill: 'white'}));
  const definitions = element('defs', {});
  for (const [id, color] of [['pattern', '#536477'], ['axiom', '#477bc2']]) {
    const marker = element('marker', {id, viewBox: '0 0 10 8', refX: 9, refY: 4,
      markerWidth: 9, markerHeight: 8, orient: 'auto'});
    marker.append(element('path', {d: 'M0 0L10 4L0 8Z', fill: color}));
    definitions.append(marker);
  }
  svg.append(definitions);
  const edgeLabels = [];
  cy.edges().forEach(edge => {
    const color = edge.data('asserted') ? '#536477' : '#477bc2';
    const arrow = edge.data('asserted') ? 'pattern' : 'axiom';
    const start = edge.sourceEndpoint();
    const end = edge.targetEndpoint();
    const controls = edge.controlPoints() || [];
    const segments = edge.segmentPoints() || [];
    const xy = p => p.x + ' ' + p.y;
    let path = 'M' + xy(start);
    if (controls.length === 1) path += 'Q' + xy(controls[0]) + ' ' + xy(end);
    else if (controls.length === 2) path += 'C' + controls.map(xy).join(' ') + ' ' + xy(end);
    else path += segments.concat(end).map(p => 'L' + xy(p)).join('');
    svg.append(element('path', {
      d: path, fill: 'none', stroke: color, 'marker-end': 'url(#' + arrow + ')',
      'stroke-dasharray': edge.hasClass('type') ? '5 4' : edge.hasClass('restriction') ? '2 3' : ''
    }));
    const middle = edge.midpoint();
    edgeLabels.push(element('text', {
      x: middle.x, y: middle.y, 'text-anchor': 'middle', 'font-size': 9,
      fill: color, stroke: '#fff', 'stroke-width': 3, 'paint-order': 'stroke',
      'font-family': 'system-ui, sans-serif'
    }, edge.data('label')));
  });
  svg.append(...edgeLabels);
  cy.nodes().forEach(node => {
    const {x, y} = node.position();
    const {w, h, label} = node.data();
    svg.append(element('rect', {x: x - w / 2, y: y - h / 2, width: w, height: h, rx: 5,
      fill: node.style('background-color'), stroke: node.style('border-color')}));
    const text = element('text', {x, y: y + 4, 'text-anchor': 'middle',
      'font-size': 10, 'font-family': 'system-ui, sans-serif'}, label);
    if (measure(label, '10px') > w - 9) {
      text.setAttribute('textLength', w - 9);
      text.setAttribute('lengthAdjust', 'spacingAndGlyphs');
    }
    svg.append(text);
  });
  return new XMLSerializer().serializeToString(svg);
}

async function semantic(card) {
  const host = card.querySelector('.graph-host');
  const status = card.querySelector('.graph-status');
  const hierarchy = card.querySelector('.hierarchy');
  const topic = card.querySelector('.topic');
  if (card.dataset.initialTopic) topic.value = card.dataset.initialTopic;
  const inspection = card.querySelector('.inspection');
  const details = card.querySelector('.triple-details');
  const search = card.querySelector('.triple-search');
  const textList = card.querySelector('.triples');
  const response = await fetch('graph.json');
  if (!response.ok) throw Error('Could not load the generated RDF graph.');
  const graph = await response.json();
  let visible = [], cy, generation = 0;
  const node = id => graph.nodes[id];
  const fit = () => cy?.fit(cy.elements(), 25);
  const zoom = factor => {
    if (cy) cy.zoom({level: cy.zoom() * factor,
      renderedPosition: {x: cy.width() / 2, y: cy.height() / 2}});
  };
  const describe = n => [n.label, n.kind, n.iri || n.term, n.definition,
    ...(n.comments || []), ...(n.types || []).map(t => 'Type ' + t)].filter(Boolean).join('\n');
  function triple(edge) {
    return [edge.source, edge.predicate, edge.target].map(id => node(id).term).join(' ') + ' .';
  }
  function showEdge(edge) {
    inspection.textContent = (edge.asserted ? 'Asserted in pattern' : 'Asserted in ontology closure')
      + '\n' + triple(edge) + '\n' + describe(node(edge.predicate));
  }
  function listTriples() {
    if (!details.open) return;
    const fragment = document.createDocumentFragment();
    const match = search.value.toLowerCase().trim();
    for (const edge of visible) {
      const text = triple(edge);
      const label = [edge.source, edge.predicate, edge.target].map(id => node(id).label).join(' → ');
      if (match && !(text + ' ' + label).toLowerCase().includes(match)) continue;
      const row = document.createElement('button');
      row.type = 'button';
      row.textContent = label + '\n' + text;
      row.onclick = () => {
        showEdge(edge);
        if (cy) {
          cy.elements().unselect();
          cy.getElementById(edge.id).select();
        }
        let report = details.querySelector('output');
        if (!report) {
          report = document.createElement('output');
          report.className = 'inspection';
          textList.before(report);
        }
        report.textContent = inspection.textContent;
        report.scrollIntoView({block: 'nearest'});
      };
      fragment.append(row);
    }
    textList.replaceChildren(fragment);
  }
  async function render() {
    const request = ++generation;
    const mode = hierarchy.value;
    const focus = graph.edges.filter(e =>
      e.asserted && (!topic.value || e.topics.includes(topic.value)));
    let hierarchyEdges = graph.edges.filter(e =>
      !e.asserted && mode !== 'pattern' &&
      (e.hierarchy === 'direct' || (mode === 'full' && e.hierarchy)));
    if (topic.value) {
      // Expand hierarchy only from terms in the currently visible ABox excerpt.
      const reached = new Set(focus.flatMap(e => [e.source, e.target]));
      let grew = true;
      while (grew) {
        grew = false;
        for (const edge of hierarchyEdges) {
          if (reached.has(edge.source) && !reached.has(edge.target)) {
            reached.add(edge.target);
            grew = true;
          }
        }
      }
      hierarchyEdges = hierarchyEdges.filter(e =>
        reached.has(e.source) && reached.has(e.target));
    }
    visible = focus.concat(hierarchyEdges);
    const count = visible.filter(e => e.asserted).length;
    const description = count + ' of ' + graph.assertedCount + ' asserted triples · '
      + visible.filter(e => e.hierarchy).length + ' ontology triples';
    status.textContent = 'Laying out graph… ' + description;
    inspection.textContent = 'Select a node or relationship to inspect it.';
    listTriples();
    const edges = visible.map(e => ({...e, label: node(e.predicate).label}));
    const ids = new Set(edges.flatMap(e => [e.source, e.target]));
    const nodes = [...ids].map(id => {
      const n = node(id);
      const label = n.label.length > 58 ? n.label.slice(0, 55) + '…' : n.label;
      const className = n.kind === 'Literal' ? 'literal' : n.kind === 'Blank node' ? 'blank' :
        n.kind === 'Class' ? 'class' : '';
      const w = Math.min(205, Math.max(62, measure(label, '600 11px') + 22));
      return {group: 'nodes', classes: className, data: {id, label, w,
        textWidth: w - 10, h: measure(label, '600 11px') > w - 10 ? 44 : 30}};
    });
    let positions;
    try {
      if (nodes.length) positions = await layeredPositions(nodes, edges, edges.length < 320);
    } catch (error) {
      console.warn('ELK layout fell back to grid', error);
    }
    if (request !== generation) return;
    cy?.destroy();
    nodes.forEach(n => { n.position = positions?.get(n.data.id); });
    const pairs = new Map();
    const pair = edge => [edge.source, edge.target].sort().join('|');
    edges.forEach(edge => pairs.set(pair(edge), (pairs.get(pair(edge)) || 0) + 1));
    const elements = nodes.concat(edges.map(edge => ({
      group: 'edges', data: edge,
      classes: [edge.kind, edge.asserted ? '' : 'axiom', pairs.get(pair(edge)) > 1 ? 'multi' : ''].join(' ')
    })));
    cy = cytoscape({
      container: host, elements, style: styles, minZoom: 0.015, maxZoom: 5,
      boxSelectionEnabled: false, userZoomingEnabled: false,
      layout: {name: positions ? 'preset' : 'grid'}
    });
    host._cyreg = {cy};
    cy.on('tap mouseover', 'node', e => { inspection.textContent = describe(node(e.target.id())); });
    cy.on('tap mouseover', 'edge', e => showEdge(e.target.data()));
    fit();
    status.textContent = description + (positions || !nodes.length ? '' : ' · Grid fallback');
  }
  function update() {
    render().catch(error => { status.textContent = error.message; });
  }
  const resize = new ResizeObserver(() => { cy?.resize(); fit(); });
  resize.observe(host);
  hierarchy.onchange = topic.onchange = update;
  details.ontoggle = search.oninput = listTriples;
  document.querySelectorAll('[data-topic]').forEach(button => button.onclick = () => {
    const target = button.closest('.pattern-pair');
    if (target) target.appendChild(card);
    topic.value = button.dataset.topic;
    hierarchy.value = 'pattern';
    update();
    card.scrollIntoView();
    topic.focus({preventScroll: true});
  });
  const firstPair = document.querySelector('.integrated-guidance .pattern-pair');
  if (firstPair) {
    firstPair.appendChild(card);
    const firstButton = firstPair.querySelector('[data-topic]');
    if (firstButton) topic.value = firstButton.dataset.topic;
  }
  host.onkeydown = e => keyboard(e, zoom, (x, y) => cy?.panBy({x, y}), fit);
  host.addEventListener('wheel', e => {
    if (!cy) return;
    e.preventDefault();
    const rect = host.getBoundingClientRect();
    cy.zoom({level: cy.zoom() * (e.deltaY < 0 ? 1.12 : 0.89),
      renderedPosition: {x: e.clientX - rect.left, y: e.clientY - rect.top}});
  }, {passive: false});
  card.querySelectorAll('[data-action]').forEach(button => button.onclick = async () => {
    const action = button.dataset.action;
    try {
      if (action === 'fullscreen') fullscreen(card);
      else if (action === 'fit') fit();
      else if (action === 'in') zoom(1.25);
      else if (action === 'out') zoom(0.8);
      else if (action === 'svg' && cy) download(svgExport(cy), 'pattern.svg', 'image/svg+xml');
      else if (action === 'png' && cy) {
        const box = cy.elements().boundingBox();
        const scale = Math.min(2, 4096 / Math.max(box.w, box.h, 1));
        const blob = await cy.png({full: true, bg: '#fff', scale, output: 'blob-promise'});
        download(blob, 'pattern.png', 'image/png');
      }
    } catch (error) {
      status.textContent = 'Export failed. ' + error.message;
    }
  });
  await render();
}

document.querySelectorAll('.schematic').forEach(schematic);
document.querySelectorAll('.semantic').forEach(graphCard => {
  semantic(graphCard).catch(error => {
    graphCard.querySelector('.graph-status').textContent = error.message;
  });
});
