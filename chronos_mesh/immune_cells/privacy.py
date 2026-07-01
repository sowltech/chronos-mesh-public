from chronos_mesh.immune_cells.base import StaticImmuneCellPlugin


class PrivacyPlugin(StaticImmuneCellPlugin):
    def __init__(self) -> None:
        super().__init__(
            name="PrivacyCell",
            version="0.2.0",
            concern_terms=("customer", "private", "personal"),
            reject_terms=("secret", "credential"),
        )
