from dataclasses import dataclass, field


@dataclass(frozen=True)
class TicketDocument:
    id: int
    database: str
    company_id: int
    name: str
    description: str = ""
    number: str | None = None
    category: str | None = None
    stage: str | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)
    priority: str | None = None
    closed: bool = False

    def text(self) -> str:
        parts = [self.name, self.description]
        if self.category:
            parts.append(f"Categoría: {self.category}")
        if self.tags:
            parts.append(f"Etiquetas: {', '.join(self.tags)}")
        filled = []
        for part in parts:
            if part:
                filled.append(part)
        return "\n".join(filled)


@dataclass(frozen=True)
class TicketMatch:
    id: int
    similarity: float
