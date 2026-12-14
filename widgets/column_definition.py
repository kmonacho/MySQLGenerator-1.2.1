
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ColumnDefinition:

    name: str
    sql_type: str = "VARCHAR"
    length: Optional[int] = 100

    display_type: str = "text"

    options: dict = field(default_factory=lambda: {
        "source_type": "manual",
        "values": [],
        "source_table": "",
        "display_field": "",
        "value_field": "",
        "depends_on": ""
    })

    constraints: dict = field(default_factory=lambda: {
        "unique": False,
        "not_null": False
    })

    default_value: Any = None
    visible: bool = True
    editable: bool = True

    def to_dict(self):

        return {
            "name": self.name,
            "sql_type": self.sql_type,
            "length": self.length,
            "display_type": self.display_type,
            "options": self.options,
            "constraints": self.constraints,
            "default_value": self.default_value,
            "visible": self.visible,
            "editable": self.editable
        }

    @classmethod
    def from_dict(cls, data):

        return cls(
            name=data["name"],
            sql_type=data.get("sql_type", "VARCHAR"),
            length=data.get("length", 100),
            display_type=data.get("display_type", "text"),
            options=data.get("options", {}),
            constraints=data.get("constraints", {}),
            default_value=data.get("default_value"),
            visible=data.get("visible", True),
            editable=data.get("editable", True)
        )
