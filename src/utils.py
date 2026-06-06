from io import BytesIO

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from src.domains.xml_parser.parser import parse_nfe, parse_nfse


def merge_parsed_data(files: list[tuple[str, bytes]], xml_type: str) -> dict:
    """
    Recebe uma lista de (filename, content) e retorna os dados parseados
    agrupados por sheet (ex: {"Resumo": [...], "Produtos": [...]}).
    """
    data: dict[str, list] = {}

    for filename, content in files:
        if not filename.lower().endswith(".xml"):
            continue

        try:
            if xml_type == "nfe":
                parsed = parse_nfe(content)
            elif xml_type == "nfse":
                parsed = parse_nfse(content)
            else:
                continue

            for sheet, rows in parsed.items():
                if isinstance(rows, dict):
                    rows = [rows]
                if sheet not in data:
                    data[sheet] = []
                data[sheet].extend(rows)

        except Exception as e:
            raise Exception(f"Erro ao processar o arquivo {filename}: {e}") from e

    return data


def generate_excel(data: dict) -> BytesIO:
    """Gera um arquivo Excel em memória a partir dos dados parseados."""
    workbook = Workbook()
    first_sheet = True

    for sheet_name, rows in data.items():
        if isinstance(rows, dict):
            rows = [rows]

        if first_sheet:
            sheet = workbook.active
            sheet.title = sheet_name
            first_sheet = False
        else:
            sheet = workbook.create_sheet(title=sheet_name)

        if not rows:
            continue

        headers = list(rows[0].keys())
        sheet.append(headers)

        for row in rows:
            sheet.append([row.get(h, "") for h in headers])

        for i, col in enumerate(sheet.columns, 1):
            max_length = 0
            for cell in col:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            sheet.column_dimensions[get_column_letter(i)].width = max_length + 2

    excel_buffer = BytesIO()
    workbook.save(excel_buffer)
    excel_buffer.seek(0)
    return excel_buffer
