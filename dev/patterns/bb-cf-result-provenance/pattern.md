# Carbon-footprint result and value representation

This building block records what a **carbon footprint result** (`MATSUS_0000076`) concerns and how its numerical value is represented. In the synthetic example the subject is an individual of **high-density polyethylene** (`PMD_0050007`) and the quantity is **2.5 kilograms**.

![Carbon-footprint result and value representation](diagrams/bb-matsus-cf-result-provenance.svg)

The result [is about (IAO_0000136)](http://purl.obolibrary.org/obo/IAO_0000136) the material and [has value specification (OBI_0001938)](http://purl.obolibrary.org/obo/OBI_0001938) a **QUDT scalar quantity value** (`PMD_0080205`). The value has [qudt:numericValue](http://qudt.org/schema/qudt/numericValue) `"2.5"^^xsd:decimal` and [qudt:hasUnit](http://qudt.org/schema/qudt/hasUnit) `unit:KiloGM`. Kilogram describes the mass unit. A usable carbon-dioxide-equivalent interpretation requires assessment context.

The minimal example covers the subject and number–unit structure. The SHACL profile checks that structure. Calculation provenance, method, system boundary and dimensional validation require additional information and constraints. `MATSUS_0000068` denotes a life cycle assessment specification. Its suitability for scoped carbon-footprint computations remains a modelling decision.

[Example Turtle](shape-data.ttl) · [SHACL profile](shape.ttl) · [Contribution extension](../bb-cf-contribution/pattern.md)
