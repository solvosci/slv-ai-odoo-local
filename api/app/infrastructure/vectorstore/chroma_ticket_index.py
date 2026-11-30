from math import isfinite

import chromadb
from langchain_ollama import OllamaEmbeddings

from ...application.errors.service_unavailable import ServiceUnavailable
from ...application.ports.ticket_index import TicketIndex
from ...domain.entities.ticket_document import TicketDocument, TicketMatch

MAX_TEXT_CHARS = 6000


class ChromaTicketIndex(TicketIndex):

    def __init__(self, host, port, collection, embedding_model, ollama_url):
        self.host = host
        self.port = port
        self.collection_name = collection
        self.embeddings = OllamaEmbeddings(model=embedding_model, base_url=ollama_url)
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            try:
                client = chromadb.HttpClient(host=self.host, port=self.port)
                self._collection = client.get_or_create_collection(
                    name=self.collection_name,
                    configuration={"hnsw": {"space": "cosine"}},
                )
            except Exception as e:
                raise ServiceUnavailable(f"Chroma no disponible: {e}") from e
        return self._collection

    def upsert(self, tickets):
        texts = []
        ids = []
        metadatas = []
        for ticket in tickets:
            texts.append(ticket.text()[:MAX_TEXT_CHARS])
            ids.append(self._id(ticket.database, ticket.id))
            metadatas.append(self._metadata(ticket))
        vectors = self._embed(self.embeddings.embed_documents, texts)
        self._run(
            self.collection.upsert,
            ids=ids,
            documents=texts,
            embeddings=vectors,
            metadatas=metadatas,
        )

    def delete(self, database, ticket_ids):
        ids = []
        for ticket_id in ticket_ids:
            ids.append(self._id(database, ticket_id))
        self._run(self.collection.delete, ids=ids)

    def search(self, database, company_ids, query, limit, closed=None):
        conditions = [{"database": database}, {"company_id": {"$in": company_ids}}]
        if closed is not None:
            conditions.append({"closed": closed})
        vector = self._embed(self.embeddings.embed_query, query[:MAX_TEXT_CHARS])
        count = self._run(self.collection.count)
        if count == 0:
            return []
        n_results = limit
        if count < limit:
            n_results = count
        result = self._run(
            self.collection.query,
            query_embeddings=[vector],
            n_results=n_results,
            where={"$and": conditions},
            include=["distances"],
        )
        keys = result["ids"][0]
        distances = result["distances"][0]
        if len(keys) != len(distances):
            raise ValueError("Chroma returned a different number of ids and distances")

        matches = []
        for index in range(len(keys)):
            key = keys[index]
            ticket_id = int(key.rpartition(":")[2])
            similarity = self._similarity(distances[index])
            matches.append(TicketMatch(id=ticket_id, similarity=similarity))
        return matches

    @staticmethod
    def _id(database, ticket_id):
        return f"{database}:{ticket_id}"

    @staticmethod
    def _metadata(t: TicketDocument):
        metadata = {
            "database": t.database,
            "company_id": t.company_id,
            "name": t.name,
            "closed": t.closed,
            "number": t.number,
            "category": t.category,
            "stage": t.stage,
            "priority": t.priority,
        }
        clean = {}
        for key in metadata:
            if metadata[key] is not None:
                clean[key] = metadata[key]
        return clean

    @staticmethod
    def _similarity(distance):
        if not isfinite(distance):
            return 0.0
        similarity = 1.0 - distance
        if similarity > 1.0:
            similarity = 1.0
        if similarity < 0.0:
            similarity = 0.0
        return round(similarity, 4)

    @staticmethod
    def _embed(func, value):
        try:
            return func(value)
        except Exception as e:
            raise ServiceUnavailable(f"Ollama no disponible para embeddings: {e}") from e

    @staticmethod
    def _run(func, **kwargs):
        try:
            return func(**kwargs)
        except Exception as e:
            raise ServiceUnavailable(f"Chroma falló: {e}") from e
