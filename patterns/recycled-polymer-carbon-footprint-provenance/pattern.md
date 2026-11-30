# Recycled polymer processing and carbon-footprint provenance

## Purpose and scope

This integrated example connects physical batch genealogy, inventory evidence and carbon-footprint results for synthetic high-density polyethylene bottle production. It demonstrates how Mat.Sus, PMDco and OBI terms support traceability. The values exercise the graph and validation queries.

![Recycling genealogy and carbon-footprint provenance](diagrams/03-recycling-and-cf-provenance.svg)

The overview shows material flow, a sorting inventory-to-result excerpt and final-bottle contribution links. Equipment labels provide illustrative context. The Turtle retains each intermediate batch and the individual information records.

## Physical material and process model

Mechanical recycling `has occurrent part (BFO_0000117)` six top-level occurrences. The integrated operation has two nested constituents. Specified inputs and outputs (`OBI_0000293` and `OBI_0000299`) establish material genealogy. Explicit temporal order requires separate evidence.

| Executed occurrence | Asserted class |
| --- | --- |
| Sorting | sorting process (`MATSUS_0000016`) |
| Shredding | shredding process (`MATSUS_0000093`), under PMDco dividing |
| Washing | washing (`OBI_0302888`) |
| Drying | drying process (`MATSUS_0000095`), under OBI material component separation |
| Integrated extrusion and melt filtration | manufacturing process (`PMD_0000833`) |
| Extrusion constituent | extrusion (`PMD_0200004`) |
| Melt filtration constituent | melt filtration process (`MATSUS_0000094`), under OBI filtration |
| Pelletizing | pelletizing process (`MATSUS_0000096`) |
| Downstream mixing and extrusion blow molding | mixing (`PMD_0000778`) and blow molding (`PMD_0200007`) |

![Process input and output](diagrams/bb-pmdco-process-input-output.svg)

![Process decomposition](diagrams/bb-pmdco-process-chain.svg)

The example keeps the 350 kg feed, 340 kg sorted stream, 335 kg shredded flakes, 320 kg washed flakes, 315 kg dried flakes, 310 kg extrudate and 300 kg recovered pellets as distinct individuals. The principal batch types are high-density polyethylene (`PMD_0050007`) and disconnected material entity aggregate (`PMD_0000891`). The recovered pellets also have recycled and secondary material types (`MATSUS_0000002`, `MATSUS_0000003`). Regranulation and the post-consumer input’s waste-role interval remain outside the example.

The integrated operation carries the asserted input/output and inventory boundary. Constituent flow evidence is absent. Under the pinned type closure, the extrusion constituent therefore fails PMDco’s manufacturing-process input/output SHACL requirements.

## Inventory and characterization evidence

Each of the **six top-level recycling subprocesses** has an inventory document and a sourced electricity datum. The extrusion and melt-filtration inventory describes the integrated operation as a whole. Constituent-level inventory is unspecified. Washing illustrates additional quantities of 450 L water, 1.5 kg detergent and 430 L wastewater alongside 18 kWh electricity. The life cycle inventory analysis (`MATSUS_0000066`) compiles six inventory records and the batch weighing record into an inventory document.

![Washing electricity measurement datum — P2 local profile](diagrams/p2-sourced-measurement-datum.svg)

![Washing scalar quantity value](diagrams/bb-pmdco-value-specification.svg)

P2’s sourced measurement data (`IAO_0000109`) use `dcterms:source` and `has value specification (OBI_0001938)`. The upstream PMDco closed measurement-datum shape requires `is specified output of (OBI_0000312)` to a generating assay or computation. It checks quality/value alignment when the relevant links are present, and it rejects P2’s source and label properties. The local application profile checks the sourced representation.

The illustrative polymer characterization uses a chemical composition analyzing process (`PMD_0000552`) and records **0.8% polypropylene by dry mass**. The datum refers to a local polypropylene material individual (`PMD_0050009`), a mass-fraction quality (`PMD_0020102`), the pellet batch and the dry-mass basis. The analysis and its method are synthetic.

## Carbon-footprint provenance

A computing process (`PMD_0000583`) takes the applicable system model (`MATSUS_0000072`), specification and evidence. The carbon footprint result (`MATSUS_0000076`) is a specified output and is about the assessed subject, climate change (`MATSUS_0000078`) and GWP100 (`MATSUS_0000079`). Its scalar value uses `PMD_0080205`, `qudt:numericValue` and `qudt:hasUnit`. The kilogram unit and assessment context together support the reported carbon-dioxide-equivalent meaning.

The computation is black-box. A separate inventory compilation supplies data. The case-specific specifications are currently typed as life cycle assessment specifications (`MATSUS_0000068`) and contain functional-unit, reference-flow and system-boundary specifications (`MATSUS_0000069`, `MATSUS_0000070`, `MATSUS_0000071`). Reuse of `MATSUS_0000068` for scoped computations needs review. The example does not claim a full life cycle assessment (`MATSUS_0000065`).

A 49.0 kg carbon dioxide equivalent result describes the 300 kg recycled pellets. A separate supplier computation produces the 1260.0 kg result for 700 kg of virgin resin. The bottle computation uses the supplier declaration as evidence. Mixing produces a 1000 kg blend with an illustrative 30% recycled content by mass (`MATSUS_0000081`). Pellet supply, virgin supply, mixing and blow molding results have qualitative contribution links to the 1400.0 kg final bottle result.

![Upstream carbon-footprint contributions](diagrams/bb-matsus-upstream-cf-contribution.svg)

[Carbon-footprint result and value representation](../bb-cf-result-provenance/pattern.md) explains the reusable result structure. Its [contribution extension](../bb-cf-contribution/pattern.md) describes `contributes to (MATSUS_0000077)`.

## Ontology sources and evidence boundary

The example uses the Mat.Sus development source, pinned PMDco 3.1.2, the selected module from OBI v2026-07-27, the CEON v1.0.0 process integration and Mat.Sus LOG Stage A. FoodOn drying informed the local definition. The graph has no FoodOn import or mapping. The [EU Product Environmental Footprint Circular Footprint Formula](http://data.europa.eu/eli/reco/2021/2279/oj) appears as a candidate method. Its parameters and calculations are outside scope.

## Known limitations

- Inventory, factor and supplier data are synthetic. The example exercises traceability without certifying mass balance, polypropylene content or supplier comparability.
- Contribution links establish neither addition, allocation, transitivity, method comparability nor completeness. The computation records leave equations, uncertainty and allocation unspecified.
- The local SHACL profile checks scalar structure and unit IRIs. Upstream unit typing requires QUDT unit vocabulary.

## Reproducible validation

From this pattern directory:

```powershell
python -m pip install "rdflib==7.5.0" "pyshacl>=0.30,<1"
python validation/run_queries.py
python -m pyshacl -s shape.ttl -i none -f human shape-data.ttl
```

The [runner](validation/run_queries.py) checks seven competency questions and five structural queries against exact expected rows. It audits 33 terms and exercises seven deterministic mutations including loss of the shredding type and nested melt-filtration parthood. The [SHACL profile](shape.ttl) checks selected record requirements for this scenario. For ontology consistency, merge the [source Turtle](shape-data.ttl) with catalog-resolved Mat.Sus and run ROBOT HermiT.
