# Reproduction Guide

## 1. Required tools

Install the following tools:

- Python 3.12 or later
- MySQL
- GraphDB or Apache Jena Fuseki
- Protégé

## 2. Install Python dependencies

From the repository root, run:

```bash
pip install -r requirements.txt
```

## 3. Configure the database connection

Create a local configuration file from the public example:

```bash
cp config.example.yaml config.yaml
```

Then edit `config.yaml` with your own MySQL connection parameters:

```yaml
database:
  host: "localhost"
  user: "your_username"
  password: "your_password"
  name: "your_local_prolexbase_database"

output:
  rdf_file: "rdf/prolexbase-full.ttl"
```

The full Prolexbase database is not included in this repository. The configuration file is provided only to show how the transformation script can be connected to a local Prolexbase-compatible MySQL database.

`config.yaml` is ignored by Git because it may contain private credentials.

## 4. Generate RDF/Turtle data

Run:

```bash
python scripts/generate_rdf.py --config config.yaml
```

You can also specify a custom output file:

```bash
python scripts/generate_rdf.py --config config.yaml --output rdf/prolexbase-full.ttl
```

## 5. Visualize the ontology in Protégé

Open:

```text
ontology/prolexbase-ontolex.ttl
```

The ontology file is provided in Turtle format.

## 6. Load data into GraphDB

Create a new GraphDB repository, then import one of the following files:

```text
rdf/sample.ttl
rdf/prolexbase-full.ttl
```

The full file is not included in this Git-ready package and should be obtained from the project authors or from the external dataset archive.

## 7. Run SPARQL validation queries

The validation queries are located in:

```text
sparql/
```

They include competency questions `CQ1` to `CQ10` and additional result queries `R1` to `R9`.

## 8. Expected results

Expected outputs are documented in:

```text
results/competency_question_outputs.md
results/quantitative_results.csv
results/screenshots/
```

## 9. Source and generated resource statistics

The full Prolexbase source snapshot used in the associated article contains:

- 73,863 conceptual pivots
- 231,408 prolexemes
- 42,401 derivatives
- approximately 483,475 inflected instances
- 271,853 frequency entries

The complete generated RDF graph contains:

- 6,988,636 RDF triples
- 73,863 pivots
- 417,013 generated lexical-entry resources, including prolexemes and materialized form-level entries
- 178,790 Arabic forms
- 229,944 canonical forms
- 187,069 other forms
- 42,401 derivative forms
- 16,645 aliases
- 3,805,724 multilingual links

The value 417,013 should not be interpreted as the number of relational Prolexbase prolexemes. It reflects the RDF materialization strategy, which creates resources from prolexeme rows as well as from derivative and instance-level tables.
