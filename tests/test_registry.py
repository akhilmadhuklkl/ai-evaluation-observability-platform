from app.adapters.fake import FakeApplicationAdapter
from app.adapters.registry import create_adapter
from app.adapters.sourcepilot import SourcePilotAdapter
from app.adapters.tool_calling import ToolCallingAssistantAdapter


def test_registry_creates_registered_adapters() -> None:
    assert isinstance(create_adapter("fake"), FakeApplicationAdapter)
    assert isinstance(create_adapter("sourcepilot"), SourcePilotAdapter)
    assert isinstance(create_adapter("tool-calling"), ToolCallingAssistantAdapter)


def test_registry_passes_adapter_options() -> None:
    adapter = create_adapter("sourcepilot", base_url="http://sourcepilot.test")

    assert isinstance(adapter, SourcePilotAdapter)
    assert adapter.base_url == "http://sourcepilot.test"
