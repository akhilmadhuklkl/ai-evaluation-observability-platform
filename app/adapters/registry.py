"""Known application adapters for the command-line runner."""

from collections.abc import Callable

from app.adapters.base import AIApplicationAdapter
from app.adapters.fake import FakeApplicationAdapter
from app.adapters.sourcepilot import SourcePilotAdapter

AdapterFactory = Callable[[], AIApplicationAdapter]

ADAPTER_FACTORIES: dict[str, AdapterFactory] = {
    "fake": FakeApplicationAdapter,
    "sourcepilot": SourcePilotAdapter,
}


def create_adapter(name: str) -> AIApplicationAdapter:
    try:
        factory = ADAPTER_FACTORIES[name]
    except KeyError as exc:
        available = ", ".join(sorted(ADAPTER_FACTORIES))
        raise ValueError(f"unknown adapter '{name}'. Available adapters: {available}") from exc
    return factory()
