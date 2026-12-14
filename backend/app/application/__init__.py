"""Application layer: use cases, ports and application services.

Dependencies point inward to the domain. This layer may import the domain, but
never FastAPI, SQLAlchemy, AWS SDKs or AI provider SDKs.
"""
