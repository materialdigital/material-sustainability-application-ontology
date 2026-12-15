# Material Sustainability Application Ontology (MatSus)

MatSus is a material-centred application ontology based on the
[Platform MaterialDigital Core Ontology (PMDco)](https://github.com/materialdigital/core-ontology).

It aims to connect materials science and engineering (MSE) with
sustainability-related properties, processes, assessments and information
across material life cycles.

## Scope

MatSus approaches material sustainability through six conceptual dimensions.

<p align="center">
  <img src="docs/pattern-viewer/assets/material-sustainability-scope.svg"
       alt="Six dimensions of material sustainability"
       width="500">
</p>

| Dimension | Scope |
|---|---|
| Circularity | Recyclability and secondary resources |
| Footprint | Resource intensity and emission metrics |
| Parsimony | Material reduction and lean engineering |
| Longevity | Durability and service life |
| Resource Security | Sourcing provenance and supply criticality |
| Material Stewardship | Toxicity and environmental safety |

These dimensions guide ontology development. Implementation coverage
currently varies across them.

## How to use and explore

MatSus is under active development.

- [Ontology in OWL format](matsus.owl)
- [Ontology in Turtle format](matsus.ttl)
- [Ontology in JSON format](matsus.json)
- [Versions and releases](https://github.com/materialdigital/material-sustainability-application-ontology/releases)

The authoritative editable source is
[src/ontology/matsus-edit.owl](src/ontology/matsus-edit.owl).

## Modelling patterns and examples

Explore the available modelling patterns, example data and validation profiles.

- [Component end-of-use provenance](patterns/component-end-of-use-provenance/)
- [Recycled polymer carbon-footprint provenance](patterns/recycled-polymer-carbon-footprint-provenance/)
- [Building-block patterns](patterns/)

## Repository and technical resources

| Resource | Purpose |
|---|---|
| [patterns/](patterns/) | Modelling patterns and examples |
| [docs/](docs/) | Supporting documentation |
| [src/ontology/](src/ontology/) | Ontology development sources |
| [components/](src/ontology/components/) | Curated ontology and integration components |
| [imports/](src/ontology/imports/) | External ontology imports |

<details>
<summary>Development and maintenance infrastructure</summary>

MatSus is developed using OWL and managed with the
[Ontology Development Kit (ODK)](https://github.com/INCATools/ontology-development-kit).

- [Quality-control queries](src/sparql/)
- [Build and publication workflows](.github/workflows/)
- [Persistent IRI configuration](w3id/)

External ontology dependencies are pinned and reviewed before updates.

</details>

## Contribute and collaborate

We welcome contributions from researchers, industrial partners
and ontology developers.

| How to participate | Where to start |
|---|---|
| Report errors, suggest terms or raise modelling questions | [Open an issue](https://github.com/materialdigital/material-sustainability-application-ontology/issues) |
| Propose application scenarios or scientific collaboration | [Contact Platform MaterialDigital](mailto:info@material-digital.de) |
| Discuss ontology development with the community | [PMD Ontology Playground](https://www.lists.kit.edu/sympa/subscribe/ontology-playground?previous_action=info) |
| Contribute to ontology development | [Contribution guidelines](CONTRIBUTING.md) |


## Authorship, maintenance and licensing

MatSus was created and edited by Dr.-Ing. Khashayar Razghandi. Maintenance is coordinated
through the MatSus issue tracker within Platform MaterialDigital.

Original MatSus content is licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Reused and adapted ontology content retains its applicable source, licence,
attribution, version and modification information.

The selected DPPO component is a MatSus adaptation of CC BY 4.0 DPPO 0.1 content.

The LOG-derived component is adapted from the Platform MaterialDigital
Application Ontology for Logistics and Supply Chain (LOG), based on upstream
`main` commit `0c89424ffc17096599d5bfdcfba783686494d49e`.
Ontology source content at that revision corresponds to LOG v1.0.2.
LOG is licensed under CC BY 4.0.

## Acknowledgements
This ontology repository was created using the
[Ontology Development Kit (ODK)](https://github.com/INCATools/ontology-development-kit)
via the
[PMD Application Ontology Template](https://github.com/materialdigital/application-ontology-template/).

