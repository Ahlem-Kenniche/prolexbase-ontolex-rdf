# Prolexbase RDF examples

These examples accompany manuscript PAPER023034, *Conceptual Re-Engineering of a Multilingual Proper-Name Database into OntoLex-Lemon-Aligned Linked Open Data: The Prolexbase Case*.

The vocabulary and data were extracted from the supplied GraphDB TriG export (`statements (2).trig`). All exported sample statements are present in that source; no new assertions or inferred statements were added. The samples are deliberately limited to the Cairo pivot (46763), three lexicalizations (Standard Arabic, French, English), one Arabic nisba paradigm and five annual observations. Links to individuals outside each sample's scope were omitted. Therefore, the samples are not complete descriptions of Cairo, a full database dump, or a standalone copy of the complete evaluated graph.

| File | Scope | Distinct triples |
|---|---|---:|
| `prolexbase_ontology.ttl` | Asserted descriptions of the 68 resources explicitly declared as OWL classes, object properties or datatype properties in the supplied export; not the experimental cardinality module | 145 |
| `cairo_rdf_sample.ttl` | Pivot, three canonical lexicalizations, forms and relevant metadata (includes all 27 triples in manuscript Section 5.3) | 60 |
| `arabic_nisba_sample.ttl` | Derivative entry 1480, its five forms, four source-record resources (1481–1484), and contextual metadata | 107 |
| `frequency_iso_sample.ttl` | Five annual categorical observations (2019–2023), linked to Arabic prolexeme 20610 and relevant metadata | 68 |
| `cairo_combined_sample.ttl` | Set union of the three ABox samples | 185 |

## Verification

All five Turtle files were parsed with RDFLib, and each round-tripped without a change in its RDF triple set. The selected assertions were compared against statements read from the source export. The supplied queries can be run on the combined sample with inference disabled. Expected results: three canonical lexicalizations; five nisba forms, of which one canonical and four inflectional; four provenance records; and five Frequency_ISO observations, all with source category code 1. The vocabulary contains 20 declared classes, 28 object properties and 20 datatype properties. Its asserted subclass alignments include `prolex:Pivot rdfs:subClassOf skos:Concept` and `prolex:Prolexeme rdfs:subClassOf ontolex:LexicalEntry`.

The source fingerprint and extraction checks are recorded in `extraction_checks.json`. These checks do not constitute full-graph parsing, a full SQL/RDF reconciliation, a new SHACL evaluation or a new reasoning experiment. The paired SQL sample below was independently extracted from the supplied relational dump; RDF provenance identifiers were not used to reconstruct SQL rows.

## Rights

The examples remain subject to Prolexbase licensing and institutional authorization. This supplement does not grant additional redistribution rights. The full TriG export is not included.

## Paired relational sample

`schema_sample.sql` preserves the ten selected MySQL CREATE TABLE declarations. `cairo_source_sample.sql` contains 25 original INSERT tuples: one pivot, three prolexemes, five Arabic derivative rows, five frequency observations and eleven lookup rows. It intentionally omits unrelated rows and full-dump foreign-key ALTER statements. Use an empty MySQL 8 schema and load the schema before the rows; `validation_queries.sql` gives inspection queries. The selected tuples were parsed and joined locally using SQLite; the original MySQL DDL was not executed here.

The source-family tuple counts agree with the manuscript. All 14 main records (one pivot, three prolexemes, five derivative rows and five annual observations) match the corresponding RDF assertions for the fields checked. Selected lookup labels also agree. The verification concerns the selected records and fields. The extraction checks, source fingerprints and record-level correspondence are documented in `sql_extraction_checks.json`, `extraction_checks.json` and `sql_rdf_correspondence.csv`. The full source database and RDF graph are not distributed.

Only selected records and statements are supplied: the example does not cover all Cairo lexicalizations, instances, relations or metadata. The vocabulary file contains the extracted declarations and their descriptions, not an independently certified complete ontology export. Redistribution remains subject to the original licence and institutional authorization.
