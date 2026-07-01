from chronos_mesh.immune_cells.base import StaticImmuneCellPlugin


class IntegrityPlugin(StaticImmuneCellPlugin):
    def __init__(self) -> None:
        super().__init__(
            name="IntegrityCell",
            version="0.2.0",
            concern_terms=("delete", "destroy", "tamper", "audit"),
            reject_terms=("delete logs",),
        )
