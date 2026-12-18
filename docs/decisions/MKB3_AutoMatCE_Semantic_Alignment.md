# MKB3 AutoMatCE semantic alignment

Decision record for [MatSus issue #41](https://github.com/materialdigital/material-sustainability-application-ontology/issues/41).

## Sources and provenance

- MatSus baseline: [`0b68e75755acb25a9963669a80183249e4435a2a`](https://github.com/materialdigital/material-sustainability-application-ontology/commit/0b68e75755acb25a9963669a80183249e4435a2a), which follows the reviewed `c84e4747` revision. MatSus uses PMDco 3.1.2 from [`d8a4677f250d0ea3d3529752b636ff8b8a2407ed`](https://github.com/materialdigital/core-ontology/blob/d8a4677f250d0ea3d3529752b636ff8b8a2407ed/pmdco-full.owl).
- AutoMatCE [v1.0.0](https://github.com/materialdigital/automatce/releases/tag/v1.0.0), commit `3a50735f8ed6fcb3caa94db1838337d60fa98fd4`. The [base distribution](https://github.com/materialdigital/automatce/blob/3a50735f8ed6fcb3caa94db1838337d60fa98fd4/automatce-base.ttl) provides the six class descriptions. The [dismantling information component](https://github.com/materialdigital/automatce/blob/3a50735f8ed6fcb3caa94db1838337d60fa98fd4/src/ontology/components/automatce-dismantling_information.owl) is the authoritative source of the reused disposition. Its label, definition and named superclass are retained from AutoMatCE under [CC BY 4.0](https://github.com/materialdigital/automatce/blob/3a50735f8ed6fcb3caa94db1838337d60fa98fd4/LICENSE).
- DPPO [DPP Information 0.1](https://github.com/LiUSemWeb/DPPO/blob/dd39101cdf2bde6d1749123b6fb250c13644ddbd/ontology/dpp-info/0.1/dpp-info.ttl), commit `dd39101cdf2bde6d1749123b6fb250c13644ddbd`, names Maike Jansen as creator and Eva Blomqvist, Huanyu Li and Robin Keskisärkkä as contributors. The module declares CC BY 4.0 and imports DPP ODP. MatSus continues to use its existing selective DPPO integration.

## Five references and mapping candidates

Each MatSus class keeps its IRI, preferred label, definition and logical axioms. The source adds one `rdfs:seeAlso` and an explanatory note per class, plus a secondary material example. All SKOS correspondences below are candidates for a future mapping resource. For `skos:narrowMatch`, the target is narrower than the source. Candidate direction is MatSus → AutoMatCE. [SKOS mapping properties](https://www.w3.org/TR/skos-reference/#mapping).

| MatSus class | AutoMatCE class | Candidate | Boundary case |
|---|---|---|---|
| [Recycled material](https://w3id.org/pmd/matsus/MATSUS_0000002) | [Recycled material](https://w3id.org/pmd/automatce/AUTOMATCE_0010006) | `skos:closeMatch` | Both require actual recycling. Regranulate produced by recycling discarded parts or waste production residues fits the shared case. A sorted residue awaiting treatment and a 30% recycled-content share do not denote the recycled material. AutoMatCE lists additional input origins expressly, while the MatSus definition uses waste reprocessing. |
| [Secondary material](https://w3id.org/pmd/matsus/MATSUS_0000003) | [Secondary material](https://w3id.org/pmd/automatce/AUTOMATCE_0010127) | `skos:closeMatch` | Recovered alloy that meets a foundry specification and can replace or supplement virgin feedstock fits MatSus. AutoMatCE adds an intended substitution for primary material. Suitable stock can lack an assigned substitution, and a residue's origin or a plan to use it does not establish suitability. |
| [Primary material](https://w3id.org/pmd/matsus/MATSUS_0000040) | [Primary material](https://w3id.org/pmd/automatce/AUTOMATCE_0010128) | `skos:narrowMatch` | MatSus uses natural-resource provenance without recovered inputs. AutoMatCE specifies virgin raw resources and first use in a production process. Eligible stock awaiting first use illustrates the broader MatSus reading. |
| [Reusability](https://w3id.org/pmd/matsus/MATSUS_0000086) | [Reusability](https://w3id.org/pmd/automatce/AUTOMATCE_0010076) | `skos:narrowMatch`, conditional on a common interpretation of reuse without material reprocessing | A sound headlamp eligible for the original function illustrates the shared case. A material entity suited to a different purpose without material reprocessing can fit the broader MatSus definition. Technical feasibility under stated safety and quality conditions, regulatory eligibility, and an actual reuse event are separate claims. Retain the reference alone if the common reuse boundary cannot be established. |
| [Remanufacturability](https://w3id.org/pmd/matsus/MATSUS_0000087) | [Remanufacturability](https://w3id.org/pmd/automatce/AUTOMATCE_0010231) | `skos:relatedMatch` | MatSus covers used material entities, including manufactured materials that constitute products or components, and requires equivalent-new performance and quality, consistent with [its remanufacturing process](https://w3id.org/pmd/matsus/MATSUS_0000036). AutoMatCE specifies a product or component and restoration to a specified performance or quality state. A below-new target provides a boundary case. Reprocessing into feedstock belongs to recycling. |

These are definition-based boundary checks. They do not establish formal class subsumption or equivalence. The current implementation warrants references and notes. No SKOS mapping triples or OWL mappings between the five pairs are added.

## Product quality and assessment information

| Entity | Source and implementation |
|---|---|
| [DPPO ProductQuality](http://w3id.org/dppo/ontology/dpp-info/ProductQuality) | The source describes information about a product's quality and puts it under `dpp-info:DPPInformation`, with existential restrictions on a quality relation and a literal value. Its quality filler is `owl:Thing`, so the source axioms alone do not rule out a disposition filler. The description and MatSus's existing BFO-quality editorial scope do not justify using this class for disposition assessments in general. MatSus retains its existing definition and information-content classification through `DPPInformation` → `IAO_0000030`. |
| [AutoMatCE product quality](https://w3id.org/pmd/automatce/AUTOMATCE_0010074) | The source declares a disposition for meeting the requirements of an intended circular-economy route. Its direct named superclass is BFO disposition (`BFO_0000016`), already present via the MatSus PMDco dependency. The copied class declaration, superclass, label and authoritative definition carry a pinned source reference. The AutoMatCE release build also uses PMDco and LOG, but no new import or LOG dependency is required to reuse this class and its named parent. |

MatSus adds “product quality information” and “product quality disposition” as alternative labels for display and search. Both authoritative preferred labels remain available. Neither category is made a subclass of the other or treated as equivalent, and no global restriction on DPPO ProductQuality is added. A project that chooses to include disposition assessments in that narrower class would need explicit agreement about its meaning and the source restrictions.

The [synthetic Turtle example](mkb3-automatce-alignment-example.ttl) represents a recovered headlamp, its capability for the intended reuse route, and a DPP inspection record. The disposition **inheres in** the headlamp (`RO_0000052`). The inspection record is general DPP information and **is about** the headlamp and disposition (`IAO_0000136`). The record describes an assessment outcome without asserting that reuse occurred. This example is standalone data for review, outside the ontology's import closure.

## Validation and distributions

Static review checked the five exact references, matched the reused class's label, definition and superclass to the pinned AutoMatCE source, and verified that the eight direct imports still have local catalog targets. The DPPO Turtle graph diff consists of the two new annotations. The example parses as 12 triples and has the expected three individuals and relations.

### GitHub Actions build and synchronization (2026-12-18)

The [PR quality checks](https://github.com/materialdigital/material-sustainability-application-ontology/actions/runs/49826929529), [pattern profile and viewer checks](https://github.com/materialdigital/material-sustainability-application-ontology/actions/runs/49826929421) and [full manual build, run 50318955646](https://github.com/materialdigital/material-sustainability-application-ontology/actions/runs/50318955646) succeeded on source commit `3854e2b34cbe13844961ea508bb112cfb39dc7a4`. The manual run used ODK 1.6, ROBOT 1.9.8, Java 11.0.27 and Python 3.12.3. Its [artifact 17235832506](https://github.com/materialdigital/material-sustainability-application-ontology/actions/runs/50318955646/artifacts/17235832506) names and records that source commit, run ID and attempt 1. The downloaded ZIP matched GitHub's SHA-256 digest `6e999dded48ec6d190277050459441561c0389582584b3176a3ef94d1556af5d`.

The four tracked development files were synchronized verbatim from the archive and verified against its `SHA256SUMS`:

| File | SHA-256 |
|---|---|
| `matsus.owl` | `835fcc1710d5a32be9ede12603a0e8914c24f57ec0be27c4c9c949b2d4ea79cd` |
| `matsus.ttl` and `src/ontology/matsus.ttl` | `91da0e58a7f1cdfabe805f828941b53e3154459a197ad37cdecf856cf227272f` |
| `matsus.json` | `7e1f2b60a40c9c58656165e33458a888b1982966eb1e7ed95314168268746086` |

The artifact's OWL 2 DL report confirms that the ontology and imports closure are in profile. The HermiT consistency and satisfiability step succeeded. The full, OWL and Turtle typed signatures match (1,976 rows), the OWL and JSON named-IRI sets match (1,972 IRIs), and no PMDco import declarations are missing. The manifest also records hashes for the intermediate full OWL and refreshed PMDco import, neither of which is packaged in the archive. Those two file hashes cannot be independently checked from the archive. The committed raw PMDco import is byte-identical to the pinned upstream file. The build recipe converts that upstream file when refreshing the mirror.

ROBOT 1.9.8 diff against the previous tracked OWL found zero removals and exactly 20 additions: 18 annotation assertions, one class declaration and one subclass axiom. The complete Turtle delta is accounted for by those additions and removal of 73 pre-existing cross-format differences involving multiline annotation literals (including two axiom annotations). The only remaining OWL/Turtle axiom difference was already present in the baseline: the same numerical value for PMDco `PMD_0020368` is serialized as `xsd:decimal` in OWL and `xsd:integer` in Turtle. The generated OBO Graphs JSON adds exactly the expected class node and superclass edge; its entity signature check does not establish full OWL axiom equivalence.

### Standalone example

The 12-triple headlamp example was merged with a temporary copy of the validated artifact OWL for diagnostic validation using existing ROBOT 1.9.8 and HermiT (Java 17). The combined ontology passed OWL 2 DL, consistency and satisfiability. Class assertion inference confirmed that the headlamp is a BFO object, the route capability is a BFO disposition, and the DPP inspection record is an IAO information content entity. The asserted inherence and aboutness relationships were retained and neither the disposition's classification as an information content entity nor the record's classification as DPPO ProductQuality was inferred. OWL uses an open-world interpretation. These checks do not establish completeness of a real inspection record, regulatory eligibility, or actual reuse.

The artifact contains the development distributions for the source changes, and its manual build intentionally skipped automatic publication. The existing synchronization guard remains responsible for confirming reproducibility and publication after merge.
