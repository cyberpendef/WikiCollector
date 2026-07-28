"""Application services for WikiCollector.

Services coordinate workflows such as collecting articles. They sit between
user-facing entry points and lower-level infrastructure such as API clients,
storage, caches, exporters, and indexes.

CONCEPT: Service layer.
    A service layer keeps orchestration logic in one place. For example, an
    article collection service can validate titles, ask an API client for data,
    save results through storage, and trigger exporters without any one module
    knowing every detail of the system.
"""

