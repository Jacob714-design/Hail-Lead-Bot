"""Mock skip-trace adapter (returns placeholder phones/emails for testing)."""
from src.models import EnrichedProperty, Property


class MockSkiptraceAdapter:
    def enrich(self, properties: list[Property]) -> list[EnrichedProperty]:
        out: list[EnrichedProperty] = []
        for i, p in enumerate(properties):
            # Fake phone/email for testing
            out.append(
                EnrichedProperty(
                    **p.model_dump(),
                    phones=["+1555123000%d" % (i % 10)],
                    emails=["owner%d@example.com" % i],
                    skip_trace_metadata={"source": "mock"},
                )
            )
        return out
