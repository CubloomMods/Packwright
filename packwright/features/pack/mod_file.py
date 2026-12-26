from dataclasses import dataclass


@dataclass(frozen=True)
class ModFile:
    """One downloadable file of a mod, as the mod platform describes it."""

    id: int  # file id on the platform
    name: str  # jar file name
    uploaded_at: str  # ISO 8601 upload time, so text order is time order
    versions: tuple[str, ...]  # Minecraft versions, loaders and sides it is built for
    size: int  # bytes
    type: str  # release, beta or alpha
