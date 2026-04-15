import config
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from typing import List, Dict, Tuple


def ocr(pdf_path: str) -> Tuple[List[Dict], List[Dict]]:
    """
    Extract text and word-level bounding boxes from PDF using Azure Document Intelligence.

    Returns:
        word_map: List of word objects with page, text, polygon, confidence
        page_dimensions: List of page width/height in inches
    """
    client = DocumentIntelligenceClient(
        endpoint=config.AZURE_DI_ENDPOINT,
        credential=AzureKeyCredential(config.AZURE_DI_KEY)
    )

    with open(pdf_path, "rb") as f:
        poller = client.begin_analyze_document("prebuilt-read", f, locale="en-US")
        result = poller.result()

    word_map = []
    page_dimensions = []

    for page in result.pages:
        page_num = page.page_number
        page_dimensions.append({
            "page": page_num,
            "width": page.width,  # inches
            "height": page.height  # inches
        })

        if page.words:
            for word in page.words:
                word_map.append({
                    "page": page_num,
                    "text": word.content,
                    "polygon": word.polygon,  # [x0,y0,x1,y1,x2,y2,x3,y3] in inches, bottom-left origin
                    "confidence": word.confidence
                })

    return word_map, page_dimensions