# Architecture

The frontend sends a query and jurisdiction filter to FastAPI. The API filters indexed documents by jurisdiction, ranks stored passages using explainable lexical retrieval, and returns source metadata plus SHA-256 provenance hashes. Optional Ollama generation receives only retrieved passages and is instructed to cite source IDs and abstain when evidence is insufficient.

Production target: PostgreSQL, migrations, object storage, full-text + vector retrieval, source-specific connectors, temporal/version filtering, human source review, citation validation and evaluation. Jurisdiction and applicable date must be filters, not just prompt instructions.
