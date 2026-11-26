# Reproduction guide

## Requirements

Install Python and the dependencies listed in `requirements.txt`. MySQL is needed for the relational example and source audits; GraphDB is needed for repository-level SPARQL and HTTP workloads. Protégé and HermiT are used for the documented OWL modules.

```bash
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS.txt
```

## Paired SQL and RDF samples

Read `supplementary/data_samples/README.md` for the scope, source identifiers and expected results. In an empty MySQL 8 schema, load `schema_sample.sql`, then `cairo_source_sample.sql`; inspect with `validation_queries.sql`. The original DDL has not been executed as part of the sample extraction verification. Load `cairo_combined_sample.ttl` into an empty RDF repository and execute the four queries in `supplementary/data_samples/queries/` independently, with inference disabled. Expected results are three canonical lexicalizations, five nisba forms, four provenance records and five temporal observations. The samples do not contain the complete graph. The extracted vocabulary is `supplementary/data_samples/prolexbase_ontology.ttl`.

## Transformation and repository-level experiments

See `generation/README.md` and `generation/source_tools/config.example.yaml`. Use authorized local data and configure the connection and input/output paths. Do not commit credentials. The source tools are provided for inspection and reuse; exact end-to-end regeneration of the evaluated graph has not been independently verified.

Consult `MANUSCRIPT_CROSSWALK.md` and the README in each experiment directory for the executed queries, measurement protocol, raw data and validation scope. The ten competency questions are in `experiments/M5_competency_questions/`; execute each separately. The OWL restrictions and SHACL profiles have different documented scopes, and the limited example is not a substitute for the full evaluated graph.

The complete SQL and RDF resources are not included. Access and reuse are subject to the original resource licence and institutional authorization.
