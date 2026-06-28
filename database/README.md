# Database Files

The transformation script requires access to the Prolexbase MySQL database.

Prolexbase is a free multilingual proper-name resource distributed under the LGPL license. This GitHub repository provides a reproducibility package for the OWL/RDF transformation workflow.

For full reproducibility, the repository may be complemented with one of the following resources:

- `schema.sql`: relational schema used by the transformation script.
- `sample_data.sql`: small sample allowing reviewers to test the script.
- a link to the official Prolexbase database dump or institutional archive, when available.

Do not commit private database credentials. Use `config.example.yaml` as a template and keep `config.yaml` local.
