from datetime import datetime

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse

from src.core.limiter import limiter
from src.domains.xml_parser.schemas import ExportRequest, ParseResponse, XmlType
from src.domains.xml_parser.service import XmlParserService

router = APIRouter(prefix="/xml-parser", tags=["XML Parser"])

EXCEL_MIME_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _get_service() -> XmlParserService:
    return XmlParserService()


@router.post("/parse", response_model=ParseResponse)
@limiter.limit("20/minute")
async def parse_xml(
    request: Request,
    xml_type: XmlType = Form(...),
    xml_files: list[UploadFile] = File(...),
) -> ParseResponse:
    files: list[tuple[str, bytes]] = []
    for upload in xml_files:
        content = await upload.read()
        files.append((upload.filename or "arquivo.xml", content))

    try:
        data = _get_service().parse(files, xml_type)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    if not data:
        raise HTTPException(status_code=400, detail="Nenhum dado válido encontrado nos arquivos enviados.")

    return ParseResponse(data=data)


@router.post("/export")
@limiter.limit("10/minute")
async def export_excel(
    request: Request,
    body: ExportRequest,
) -> StreamingResponse:
    if not body.data:
        raise HTTPException(status_code=400, detail="Nenhum dado para exportar.")

    try:
        buffer = _get_service().build_excel_buffer(body.data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
    filename = f"relatorio_{timestamp}.xlsx"

    return StreamingResponse(
        buffer,
        media_type=EXCEL_MIME_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
