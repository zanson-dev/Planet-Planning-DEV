from dataclasses import dataclass


@dataclass
class Document:
    document_id: int | None
    employee_id: int | None
    file_name: str
    file_path: str
    category: str | None
    visibility: str | None
    uploaded_by: int | None
    uploaded_at: str | None
