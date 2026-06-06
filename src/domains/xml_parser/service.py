from io import BytesIO

from src.domains.xml_parser.schemas import XmlType
from src.utils import generate_excel, merge_parsed_data


class XmlParserService:
    def parse(self, files: list[tuple[str, bytes]], xml_type: XmlType) -> dict:
        """Processa os arquivos XML e retorna os dados agrupados por sheet."""
        return merge_parsed_data(files, xml_type)

    def build_excel_buffer(self, data: dict) -> BytesIO:
        """Gera o buffer Excel a partir dos dados parseados."""
        return generate_excel(data)
