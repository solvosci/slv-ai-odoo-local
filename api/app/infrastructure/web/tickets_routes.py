from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool

from ...application.errors.service_unavailable import ServiceUnavailable
from ...application.use_cases.delete_tickets import DeleteTicketsUseCase
from ...application.use_cases.ingest_tickets import IngestTicketsUseCase
from ...application.use_cases.search_tickets import SearchTicketsUseCase
from .schemas.ticket_schemas import DeleteRequest, IngestRequest, SemanticContextRequest


def create_tickets_router(
    ingest: IngestTicketsUseCase,
    delete: DeleteTicketsUseCase,
    search: SearchTicketsUseCase,
) -> APIRouter:
    router = APIRouter(prefix="/tickets", tags=["tickets"])

    async def run(func, *args):
        try:
            return await run_in_threadpool(func, *args)
        except ServiceUnavailable as e:
            raise HTTPException(status_code=503, detail=str(e)) from e

    @router.post("/ingest")
    async def ingest_tickets(body: IngestRequest):
        documents = []
        for ticket in body.tickets:
            documents.append(ticket.to_document(body.database))
        ingested = await run(ingest.execute, documents)
        return {"ingested": ingested}

    @router.post("/delete")
    async def delete_tickets(body: DeleteRequest):
        deleted = await run(delete.execute, body.database, body.ticket_ids)
        return {"deleted": deleted}

    @router.post("/semantic-context")
    async def semantic_context(body: SemanticContextRequest):
        matches = await run(
            search.execute, body.database, body.company_ids, body.query, body.limit, body.closed)
        result = []
        for match in matches:
            result.append({"id": match.id, "similarity": match.similarity})
        return {"matches": result}

    return router
