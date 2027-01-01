from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import yaml

from .cmf import CMFLoader, PSOBuilder


@dataclass(slots=True)
class RegistryEntry:
    """A canonical registry entry for a type-specific object definition."""

    name: str
    kind: str
    source: str
    udi: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    payload: dict[str, Any] = field(default_factory=dict)


class ObjectRegistry:
    """Minimal registry for pane, menu, chroma, border, and framework objects."""

    def __init__(self) -> None:
        self._entries: dict[str, RegistryEntry] = {}
        self._aliases: dict[str, set[str]] = {}

    def register(self, entry: RegistryEntry) -> RegistryEntry:
        key = entry.udi or f"{entry.kind}:{entry.name}"
        if key in self._entries:
            raise ValueError(f"Object registry identity already registered: {key}")
        self._entries[key] = entry
        for alias in {entry.name, entry.udi}:
            if alias:
                self._aliases.setdefault(alias, set()).add(key)
        return entry

    def resolve(self, reference: str) -> RegistryEntry:
        direct = self._entries.get(reference)
        if direct is not None:
            return direct

        matches = self._aliases.get(reference, set())
        if len(matches) == 1:
            return self._entries[next(iter(matches))]
        if len(matches) > 1:
            kinds = sorted(self._entries[key].kind for key in matches)
            raise KeyError(
                f"Ambiguous object registry entry: {reference} ({', '.join(kinds)})"
            )
        raise KeyError(f"Unknown object registry entry: {reference}")

    def resolve_payload(self, reference: str, *, expected_kind: str | None = None) -> dict[str, Any]:
        entry = self.resolve(reference)
        if expected_kind is not None and entry.kind != expected_kind:
            raise KeyError(
                f"Object registry entry {reference!r} has kind {entry.kind!r}, expected {expected_kind!r}"
            )
        if not entry.payload:
            raise KeyError(f"Object registry entry {reference!r} has no resolved payload")
        return dict(entry.payload)

    def list_entries(self) -> list[RegistryEntry]:
        return list(self._entries.values())


class RegistryLoader:
    """Registers object definitions and builds PSO runtime objects from CMF payloads."""

    @staticmethod
    def load_registry(registry_data: dict[str, Any] | list[dict[str, Any]]) -> ObjectRegistry:
        registry = ObjectRegistry()

        if isinstance(registry_data, dict):
            items = registry_data.items()
        else:
            items = []
            for item in registry_data:
                if not isinstance(item, dict):
                    raise TypeError("Registry entries must be dictionaries")
                raw_name = item.get("name") or item.get("id")
                if raw_name in (None, ""):
                    raise ValueError("Registry entry requires a name or id")
                name = str(raw_name)
                items.append((name, item))

        for name, entry_data in items:
            if isinstance(entry_data, RegistryEntry):
                registry.register(entry_data)
                continue

            if not isinstance(entry_data, dict):
                raise TypeError(f"Registry entry for {name!r} must be a dictionary or RegistryEntry")

            kind = str(entry_data.get("kind", "unknown"))
            source = str(entry_data.get("source", name))
            metadata = dict(entry_data.get("metadata", {}))
            udi = entry_data.get("udi")
            entry = RegistryEntry(
                name=str(name),
                udi=str(udi) if isinstance(udi, str) else None,
                kind=kind,
                source=source,
                metadata=metadata,
                payload=dict(entry_data) if "content" in entry_data else {},
            )
            registry.register(entry)

        return registry

    @staticmethod
    def discover(directory: str | Path, registry: ObjectRegistry | None = None) -> ObjectRegistry:
        registry = registry or ObjectRegistry()
        registry_root = Path(directory)
        if not registry_root.exists():
            raise FileNotFoundError(f"Registry directory does not exist: {registry_root}")

        for yaml_path in sorted(registry_root.rglob("*.yaml")):
            payload = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise TypeError(f"Registry object must contain a YAML mapping: {yaml_path}")

            envelope = CMFLoader.load(payload)
            try:
                source_path = str(yaml_path.relative_to(registry_root))
            except ValueError:
                source_path = str(yaml_path)
            registry.register(
                RegistryEntry(
                    name=envelope.id,
                    udi=envelope.udi,
                    kind=envelope.kind,
                    source=source_path,
                    metadata=envelope.metadata,
                    payload=payload,
                )
            )

        return registry

    @staticmethod
    def build_pso(name: str, payload: dict[str, Any], registry: ObjectRegistry | None = None) -> dict[str, Any]:
        if registry is not None:
            registry.resolve(name)

        envelope = CMFLoader.load(payload)
        return PSOBuilder.build(envelope)
