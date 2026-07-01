from chronos_mesh.immune_cells.base import StaticImmuneCellPlugin


class RecoveryPlugin(StaticImmuneCellPlugin):
    def __init__(self) -> None:
        super().__init__(
            name="RecoveryCell",
            version="0.2.0",
            concern_terms=("delete", "destroy", "irreversible", "rollback"),
        )
