from pydantic import BaseModel, Field

from ....domain.entities.ticket_document import TicketDocument


class TicketBody(BaseModel):
    id: int = Field(gt=0)
    company_id: int = Field(gt=0)
    name: str = Field(min_length=1)
    description: str = ""
    number: str | None = None
    category: str | None = None
    stage: str | None = None
    tags: list[str] = Field(default_factory=list)
    priority: str | None = None
    closed: bool = False

    def to_document(self, database: str) -> TicketDocument:
        return TicketDocument(
            id=self.id,
            database=database,
            company_id=self.company_id,
            name=self.name,
            description=self.description,
            number=self.number,
            category=self.category,
            stage=self.stage,
            tags=tuple(self.tags),
            priority=self.priority,
            closed=self.closed,
        )


class IngestRequest(BaseModel):
    database: str = Field(min_length=1)
    tickets: list[TicketBody] = Field(max_length=500)


class DeleteRequest(BaseModel):
    database: str = Field(min_length=1)
    ticket_ids: list[int] = Field(max_length=1000)


class SemanticContextRequest(BaseModel):
    database: str = Field(min_length=1)
    company_ids: list[int] = Field(min_length=1)
    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)
    closed: bool | None = None
