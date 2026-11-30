from ...domain.entities.ticket_document import TicketMatch
from ..ports.ticket_index import TicketIndex


class SearchTicketsUseCase:
    def __init__(self, index: TicketIndex):
        self.index = index

    def execute(
        self,
        database: str,
        company_ids: list[int],
        query: str,
        limit: int,
        closed: bool | None = None,
    ) -> list[TicketMatch]:
        return self.index.search(database, company_ids, query, limit, closed)
