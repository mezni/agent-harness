from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[3]
CLIENT_KNOWLEDGE_DIR = ROOT_DIR / "knowledge" / "clients"


@dataclass(frozen=True)
class ClientContext:
    """Represents the business context for an enterprise client."""

    client_id: str
    rules: str


class ClientContextResolver:
    """Loads client-specific business rules."""

    def __init__(
        self,
        knowledge_dir: Path = CLIENT_KNOWLEDGE_DIR,
    ) -> None:
        self.knowledge_dir = knowledge_dir

    def resolve(self, client_id: str) -> ClientContext:
        """Load the business rules associated with a client."""

        if not client_id or not client_id.strip():
            raise ValueError("Client ID cannot be empty")

        normalized_id = client_id.strip().lower()

        knowledge_file = self.knowledge_dir / f"{normalized_id}-rules.md"

        if not knowledge_file.is_file():
            raise FileNotFoundError(
                f"Knowledge rules not found for client: {normalized_id}"
            )

        rules = knowledge_file.read_text(encoding="utf-8")

        if not rules.strip():
            raise ValueError(f"Knowledge rules are empty for client: {normalized_id}")

        return ClientContext(
            client_id=normalized_id,
            rules=rules,
        )
