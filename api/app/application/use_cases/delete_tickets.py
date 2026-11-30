from ..ports.ticket_index import TicketIndex


class DeleteTicketsUseCase:
    def __init__(self, index: TicketIndex):
        self.index = index

    def execute(self, database: str, ticket_ids: list[int]) -> int:
        if ticket_ids:
            self.index.delete(database, ticket_ids)
        return len(ticket_ids)
