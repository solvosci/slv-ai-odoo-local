from abc import ABC, abstractmethod

from ...domain.entities.ticket_document import TicketDocument, TicketMatch


class TicketIndex(ABC):
    @abstractmethod
    def upsert(self, tickets: list[TicketDocument]) -> None: ...

    @abstractmethod
    def delete(self, database: str, ticket_ids: list[int]) -> None: ...

    @abstractmethod
    def search(
        self,
        database: str,
        company_ids: list[int],
        query: str,
        limit: int,
        closed: bool | None = None,
    ) -> list[TicketMatch]: ...
