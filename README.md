# Prolexbase: OntoLex-Lemon-aligned Linked Open Data
Reproducibility supplement for *Conceptual Re-Engineering of a Multilingual Proper-Name Database into OntoLex-Lemon-Aligned Linked Open Data: The Prolexbase Case*. Aligned with the revised manuscript (26 November 2026) and its point-by-point response to reviewers, using the final section, table and figure numbering. Manuscript ID: PAPER023034. The supplement does not redistribute either document.

## Evaluated resource
Audited SQL snapshot: 30 September 2026. 73,863 pivots, 229,944 prolexemes (140,104 non-NULL labels), 42,401 derivative source rows, 481,748 instances, 16,645 aliases, one idiom and one terminology row. Source reconciliation: 769,800 typed lexical resources and 940 provenance records. Evaluated RDF graph: 12,874,966 explicit statements; 270,314 Frequency_ISO observations; 235 complete nisba paradigms.

## Repository guide
| Manuscript section | Directory | Material |
|---|---|---|
| 3.2, 6.2 | experiments/M1_sql_rdf_audit | SQL census, named label completeness, supplementary source audits |
| 6.6 | experiments/M2_external_comparison | Executed queries, 180 HTTP measurements, 27 warm-ups, JSON results and matching audits |
| 4.5, 6.2 | experiments/M3_morphology | Morphological mapping and source provenance checks |
| 6.4 | experiments/M5_competency_questions | Ten competency questions and recorded CQ6 results |
| 6.3 | experiments/M6_owl_validation | Experimental axioms, SHACL profiles, HermiT results and screenshot evidence |
| 6.1, 6.5 | experiments/M7_graphdb_performance | Original benchmark queries, raw observations, recalculated Table 8, load/memory evidence |
| 4.6 | experiments/M8_temporal_frequency | Frequency_ISO queries |
| 5 | generation | Conversion and reconstruction scripts; vocabulary declarations in source tools |
| 5.3 | supplementary/examples | Representative Cairo Turtle extract (27 triples) |
| 4.2–4.6, 5.3 | supplementary/data_samples | Extracted RDF vocabulary, paired Cairo SQL/RDF examples, source correspondence and verification queries |
| 6.3 | supplementary/ontology_validation | Read-only structural and asserted-subclass checks |
M4 transfer conditions are described in the manuscript; no cross-resource conversion experiment is claimed.

## Reproduction and limitations
Use an authorized SQL snapshot and RDF repository, disable inference for explicit audits, and configure local connection settings. Conversion and reconstruction scripts are provided; end-to-end regeneration of the evaluated graph has not been independently verified. M2 includes the executed HTTP queries, raw measurements and responses for all nine workloads. The native TXT and Turtle reports for the 217,926-triple pySHACL module are included. The strict and partitioned native SHACL reports and 235-paradigm HermiT trace remain unavailable here. Evidence is organized by validation scope (source audits, RDF queries, OWL extracts and deployment measurements). The supplement documents recorded experiments and their respective validation scopes. The limited paired examples are documented with source fingerprints and verification scope in `supplementary/data_samples/README.md`. Large data-bearing extracts, full SQL/TriG, manuscripts and reviewer correspondence are not redistributed. Check Prolexbase licensing and institutional authorization before publication or reuse; this supplement does not grant additional rights.

## Citation, licensing and reproduction
See `CITATION.cff`, `LICENSE`, `LICENSE-PROLEXBASE.md`, `DATA_STATEMENT.md` and `docs/reproduction_guide.md`. The MIT notice is retained for the originally licensed generator and associated documentation; it does not grant additional rights over other material.

## Integrity
Run `sha256sum -c SHA256SUMS.txt` from the repository root. See `EVIDENCE_STATUS.md` and `MANUSCRIPT_CROSSWALK.md` for scope, provenance and manuscript locations.

## Supplementary visual evidence
The M2 `workbench_evidence/` directory contains 27 indexed screenshots. CQ6 has a recorded TSV result and reported Workbench time, not a dedicated screenshot.
