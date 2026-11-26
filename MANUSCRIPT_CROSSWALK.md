# Manuscript and supplementary evidence crosswalk

Revised manuscript, 26 November 2026 — PAPER023034. Section, table and figure numbers follow the final manuscript. Recorded experimental evidence is retained as supplied; the paired sample checks document selected source-to-RDF correspondence.

| Topic | Manuscript location | Supporting files |
|---|---|---|
| SQL census and label completeness (M1/M3) | 3.2, 6.2; Tables 2 and 6 | `experiments/M1_sql_rdf_audit/`; `experiments/M3_morphology/` |
| Related-work comparison | 2.1–2.2; Table 1 | Bibliography in manuscript (not an empirical benchmark) |
| Arabic derivation, inflection and provenance | 4.5, 6.2, 6.7; Table 6 | `experiments/M3_morphology/` |
| Model and generation (M4) | 4–5; Tables 3–5; Algorithm 1; Figs. 1A, 1B and 3 | `generation/source_tools/`; `supplementary/ontology_validation/09_confirmed_subclasses.rq` |
| Representative Cairo Turtle | 5.3 | `supplementary/examples/cairo_pivot_section_5_3.ttl` (27 distinct triples, also confirmed in the supplied TriG) |
| Paired source and RDF samples | 4.2–4.6, 5.3 | `supplementary/data_samples/` (25 SQL rows, 185 ABox triples, 145 vocabulary triples; documented selected-record correspondence) |
| Competency questions (M5) | 6.4; Table 7 | `experiments/M5_competency_questions/CQ1.rq` through `CQ10.rq`; `CQ6_results.tsv` |
| Structural and logical checks (M6) | 6.3; Eqs. (1)–(5) | `experiments/M6_owl_validation/validation_summary.json`; native nisba pySHACL TXT/TTL; HermiT results JSON; experimental schemas and SPARQL checks |
| Performance (M7) | 6.1, 6.5; Table 8; Fig. 5 | `experiments/M7_graphdb_performance/results/raw_timings.csv`; `recalculated_table8.csv`; load and memory JSON and screenshots |
| External retrieval (M2) | 6.6, 7.1; Table 9 | `experiments/M2_external_comparison/benchmark/` (queries, raw JSON, timings and summary); matching CSVs and screenshots |
| Frequency_ISO (M8) | 4.6, 7.2; Table 2; Fig. 4 | `experiments/M8_temporal_frequency/counts.rq` |
| Availability and limits | 5.4, 7.2, Data Availability Statement, Appendix | `README.md`; `EVIDENCE_STATUS.md`; `generation/README.md`; `generation/source_tools/DATA_STATEMENT.md` |

## Interpretation and evidence boundaries
- The final graph census is 12,874,966 explicit statements; the recorded import log reports 12,874,948 added statements. These are distinct reported measurements, not interchangeable counts.
- Table 8 and Table 9 numerical summaries were checked against the supplied timing series (20 measured requests per workload, excluding warm-ups). Small differences at the last decimal can arise from rounding the stored raw values. See `TIMING_ALIGNMENT_CHECK.csv`.
- The native TXT/Turtle report for the 217,926-triple nisba SHACL module is present. The original strict/partitioned full native reports and the original 3,938 ms HermiT trace are not included. The standalone HermiT JSON is for the reduced experimental OWL module. See the M6 README for exact scope.
- CQ6 is a transcription of five reported bindings and a Workbench time, not a native result export. No dedicated screenshot is included.
- Vocabulary declarations are in the supplied generation source tools; experimental OWL schemas are separate. The supplied TriG vocabulary extract contains asserted descriptions of the 68 explicitly declared OWL resources (145 triples). It is not an independently certified complete native ontology export. See `supplementary/data_samples/`.
- Full SQL and RDF datasets and large data-bearing extracts are withheld under the stated redistribution conditions. Full end-to-end regeneration and idempotence remain unverified; cross-resource transfer and independent semantic/linguistic accuracy evaluation are future work.
