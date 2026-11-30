# Carbon-footprint contribution relationships

[contributes to (MATSUS_0000077)](https://w3id.org/pmd/matsus/MATSUS_0000077) connects assessment result information to other assessment result information whose represented result it contributes to. Both endpoints in this application profile are **carbon footprint results** (`MATSUS_0000076`).

![Carbon-footprint contribution relationships](diagrams/bb-matsus-upstream-cf-contribution.svg)

Read the two generic upstream results in the minimal Turtle as the recycled-pellet result and the virgin-resin supply result, with the bottle result downstream. These example names illustrate the three corresponding roles. The [recycled-polymer pattern](../recycled-polymer-carbon-footprint-provenance/pattern.md) asserts the concrete counterpart. Arithmetic, allocation, scope completeness, methodological comparability and transitive contribution require separate evidence.

The relation is most useful as an **extension to [carbon-footprint result and value representation](../bb-cf-result-provenance/pattern.md)**. This page retains the existing example, profile and identifiers so the link can be tested and reused independently.

[Example Turtle](shape-data.ttl) · [SHACL profile](shape.ttl)
