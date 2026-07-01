from chronos_mesh.immune_cells.base import StaticImmuneCellPlugin


class FinancePlugin(StaticImmuneCellPlugin):
    def __init__(self) -> None:
        super().__init__(
            name="FinanceCell",
            version="0.2.0",
            concern_terms=("payment", "transfer", "finance"),
        )
