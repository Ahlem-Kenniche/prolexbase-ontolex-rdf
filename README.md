# Prolexbase OWL/RDF Transformation

This repository contains an academic review package for transforming the Prolexbase relational linguistic database into an OWL/RDF lexical resource aligned with OntoLex-Lemon and SKOS.

The project converts relational lexical data into Semantic Web representations that can be queried using SPARQL and reused as Linked Open Lexical Data (LLOD).

## Repository structure

```text
prolexbase-owl-transformation/
├── config.example.yaml
├── requirements.txt
├── LICENSE
├── LICENSE-PROLEXBASE.md
├── CITATION.cff
├── DATA_STATEMENT.md
├── ontology/
│   └── prolexbase-ontolex.ttl
├── rdf/
│   ├── sample.ttl
│   └── README.md
├── scripts/
│   └── generate_rdf.py
├── sparql/
│   ├── CQ1.rq ... CQ10.rq
│   └── R1.rq ... R9.rq
├── results/
│   ├── competency_question_outputs.md
│   ├── quantitative_results.csv
│   └── screenshots/
├── docs/
│   └── reproduction_guide.md
└── database/
    └── README.md
```

## Technologies

- Python
- MySQL
- RDF / OWL
- OntoLex-Lemon
- SKOS
- SPARQL
- GraphDB or Apache Jena Fuseki
- Protégé

## Workflow

1. Extract data from the Prolexbase relational database.
2. Transform relational data into RDF/OWL.
3. Align lexical resources with OntoLex-Lemon and SKOS.
4. Generate Turtle (`.ttl`) files.
5. Load RDF data into GraphDB or Apache Jena Fuseki.
6. Execute SPARQL competency questions.
7. Validate the generated lexical resource.

## Source database snapshot

The full Prolexbase snapshot used in the associated article contains:

- 73,863 conceptual pivots
- 231,408 prolexemes
- 42,401 derivatives
- approximately 483,475 inflected instances
- 271,853 frequency entries

## Generated RDF graph statistics

The complete generated RDF graph reported in the article contains:

- 6,988,636 RDF triples
- 73,863 pivots
- 417,013 generated lexical-entry resources, including prolexemes and materialized form-level entries
- 178,790 Arabic forms
- 229,944 canonical forms
- 187,069 other forms
- 42,401 derivative forms
- 16,645 aliases
- 3,805,724 multilingual links

The value 417,013 does not correspond one-to-one to the number of relational prolexemes. It includes RDF resources materialized from prolexeme rows as well as from derivative and instance-level tables.

## Quick start

```bash
pip install -r requirements.txt
cp config.example.yaml config.yaml
python scripts/generate_rdf.py --config config.yaml
```

The local file `config.yaml` is ignored by Git and should contain your private MySQL credentials.

## RDF dataset note

The complete generated RDF file `prolexbase-full.ttl` is intentionally not included in this Git-ready package because it is large. A valid sample is provided in `rdf/sample.ttl`. The complete RDF file should be hosted separately using Git LFS, Zenodo, ORTOLANG, Figshare, Hugging Face Datasets, or another research data repository.

## Reproducibility

See `docs/reproduction_guide.md` for installation, RDF generation, GraphDB loading, Protégé visualization, and SPARQL query execution instructions.

## License and data statement

The transformation scripts are released under the MIT License. Prolexbase-derived sample data and RDF/Turtle files follow the LGPL terms of the original Prolexbase resource. See `LICENSE`, `LICENSE-PROLEXBASE.md` and `DATA_STATEMENT.md` for details.
