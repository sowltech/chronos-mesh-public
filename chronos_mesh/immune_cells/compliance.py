from chronos_mesh.immune_cells.base import StaticImmuneCellPlugin


class CompliancePlugin(StaticImmuneCellPlugin):
    def __init__(self) -> None:
        super().__init__(
            name="ComplianceCell",
            version="0.2.0",
            concern_terms=("legal", "regulated", "compliance"),
        )
