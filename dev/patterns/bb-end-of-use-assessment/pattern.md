# End-of-use disposition assessment and recommendation

This building block describes a used component evaluated by an **end of use disposition assessment** (`MATSUS_0000062`). Its two outputs are a finding typed as **assessment result information** (`MATSUS_0000055`) and an **end of use disposition recommendation** (`MATSUS_0000063`). “Condition finding” describes the content of this example. The asserted finding uses the generic result class.

![End-of-use disposition assessment and recommendation](diagrams/bb-matsus-end-of-use-assessment.svg)

| Relation | Use in the example |
| --- | --- |
| [evaluates (MATSUS_0000060)](https://w3id.org/pmd/matsus/MATSUS_0000060) | The assessment evaluates the used component. |
| [has specified output (OBI_0000299)](http://purl.obolibrary.org/obo/OBI_0000299) | The assessment produces the finding and recommendation information. |
| [is about (IAO_0000136)](http://purl.obolibrary.org/obo/IAO_0000136) | Both information entities are about the same component. |
| [recommends (MATSUS_0000064)](https://w3id.org/pmd/matsus/MATSUS_0000064) | An optional relationship to a represented end-of-use management process. The minimal example omits the relationship. |

The recommendation identifies a suitable course of action. Evidence of execution must come from a separately modelled process occurrence, as illustrated for the housing in the [gearbox pattern](../component-end-of-use-provenance/pattern.md).

[Example Turtle](shape-data.ttl) · [SHACL profile](shape.ttl)
