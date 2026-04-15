from typing import List, Dict


def assemble(word_map: List[Dict], page_dimensions: List[Dict]) -> List[Dict]:
    """
    Assemble page text strings and character index from word map.

    For each page, groups words into lines by Y position (tolerance 0.05 inches),
    sorts within lines by X position, concatenates with spaces between words
    and newlines between lines.

    Returns list of per-page dicts: {"page": int, "text": str, "char_index": list}
    """
    result = []
    pages = set(w["page"] for w in word_map)

    for page_num in sorted(pages):
        page_words = [w for w in word_map if w["page"] == page_num]
        if not page_words:
            continue

        # Sort words by Y then X
        page_words.sort(key=lambda w: (
            min(w["polygon"][1], w["polygon"][3], w["polygon"][5], w["polygon"][7]),  # min Y
            min(w["polygon"][0], w["polygon"][2], w["polygon"][4], w["polygon"][6])   # min X
        ))

        # Group into lines by Y tolerance
        lines = []
        current_line = []
        current_y = None
        tolerance = 0.05  # inches

        for word in page_words:
            y_coords = [word["polygon"][i] for i in range(1, 8, 2)]
            y = min(y_coords)

            if current_y is None or abs(y - current_y) > tolerance:
                if current_line:
                    lines.append(current_line)
                current_line = [word]
                current_y = y
            else:
                current_line.append(word)

        if current_line:
            lines.append(current_line)

        # Build text and char_index
        text = ""
        char_index = []
        current_offset = 0

        for line in lines:
            # Sort words in line by X
            line.sort(key=lambda w: min(w["polygon"][0], w["polygon"][2], w["polygon"][4], w["polygon"][6]))

            for word in line:
                char_index.append({
                    "char_offset": current_offset,
                    "word": word
                })
                text += word["text"]
                current_offset += len(word["text"])
                text += " "
                current_offset += 1

            # Replace last space with newline
            if text.endswith(" "):
                text = text[:-1] + "\n"
                current_offset = current_offset - 1 + 1

        result.append({
            "page": page_num,
            "text": text,
            "char_index": char_index
        })

    return result