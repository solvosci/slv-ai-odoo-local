from ...domain.entities.ticket_document import TicketDocument
from ..ports.ticket_index import TicketIndex


class IngestTicketsUseCase:
    def __init__(self, index: TicketIndex):
        self.index = index

    def execute(self, tickets: list[TicketDocument]) -> int:
        if tickets:
            self.index.upsert(tickets)
        return len(tickets)
