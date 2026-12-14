"""Test-only API context shared by fixtures and test modules."""

from dataclasses import dataclass

from fastapi.testclient import TestClient

from app.infrastructure.database.session import Database


@dataclass(frozen=True, slots=True)
class ApiContext:
    """A running API instance backed by a seeded temporary database."""

    client: TestClient
    database: Database
