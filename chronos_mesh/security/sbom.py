from __future__ import annotations

from importlib.metadata import distributions


def generate_sbom() -> dict[str, object]:
    packages = []
    for dist in distributions():
        name = dist.metadata["Name"]
        if name:
            packages.append({"name": name, "version": dist.version})
    return {
        "format": "chronos-mesh-local-sbom",
        "package_count": len(packages),
        "packages": sorted(packages, key=lambda item: str(item["name"]).lower()),
    }
