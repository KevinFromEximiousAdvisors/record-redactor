import config
from typing import List, Dict


def combine_rect(rectA: tuple, rectB: tuple) -> tuple:
    """
    Merge two (x0, y0, x1, y1) rectangles into their bounding rectangle.
    Adopted from Microsoft Presidio PDF annotation sample.
    """
    return (
        min(rectA[0], rectB[0]),  # leftmost x
        min(rectA[1], rectB[1]),  # bottommost y
        max(rectA[2], rectB[2]),  # rightmost x
        max(rectA[3], rectB[3])   # topmost y
    )


def polygon_to_rect(polygon: List[float]) -> tuple:
    """Convert polygon [x0,y0,x1,y1,x2,y2,x3,y3] to rect (x0,y0,x1,y1)"""
    x_coords = polygon[0::2]
    y_coords = polygon[1::2]
    return (min(x_coords), min(y_coords), max(x_coords), max(y_coords))


def resolve(entities: List[Dict], page_assemblies: List[Dict]) -> List[Dict]:
    """
    Map detected entities to bounding boxes for redaction.

    Only processes TARGET_ENTITIES, not OBSERVE_ONLY.

    Returns redaction_map: list of {"page": int, "rect_inches": (x0,y0,x1,y1), "entity_type": str, "score": float, "text": str}
    """
    redaction_map = []

    for entity in entities:
        if entity["entity_type"] not in config.TARGET_ENTITIES:
            continue

        page_num = entity["page"]
        page_assembly = next((pa for pa in page_assemblies if pa["page"] == page_num), None)
        if not page_assembly:
            continue

        char_index = page_assembly["char_index"]
        overlapping_words = []

        for entry in char_index:
            word_start = entry["char_offset"]
            word_end = word_start + len(entry["word"]["text"])
            if word_start < entity["end"] and word_end > entity["start"]:
                overlapping_words.append(entry["word"])

        if not overlapping_words:
            continue

        # Convert polygons to rects and merge
        rects = [polygon_to_rect(word["polygon"]) for word in overlapping_words]
        merged_rect = rects[0]
        for rect in rects[1:]:
            merged_rect = combine_rect(merged_rect, rect)

        # Add padding
        pad = config.BBOX_PADDING_INCHES
        padded_rect = (
            merged_rect[0] - pad,
            merged_rect[1] - pad,
            merged_rect[2] + pad,
            merged_rect[3] + pad
        )

        redaction_map.append({
            "page": page_num,
            "rect_inches": padded_rect,
            "entity_type": entity["entity_type"],
            "score": entity["score"],
            "text": entity["text"]
        })

    return redaction_map