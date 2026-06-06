from typing import Literal

from pydantic import BaseModel

XmlType = Literal["nfe", "nfse"]


class ParseResponse(BaseModel):
    data: dict[str, list[dict]]


class ExportRequest(BaseModel):
    data: dict[str, list[dict]]
