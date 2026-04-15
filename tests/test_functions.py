import pytest
import pymupdf
from resolver import combine_rect, polygon_to_rect
from redactor import azure_inches_to_pymupdf


def test_combine_rect():
    # Test merging two rectangles
    rect1 = (0, 0, 1, 1)
    rect2 = (0.5, 0.5, 1.5, 1.5)
    result = combine_rect(rect1, rect2)
    assert result == (0, 0, 1.5, 1.5)

    # Test same rectangle
    result = combine_rect(rect1, rect1)
    assert result == rect1


def test_polygon_to_rect():
    # Simple rectangle polygon
    polygon = [0, 0, 1, 0, 1, 1, 0, 1]
    result = polygon_to_rect(polygon)
    assert result == (0, 0, 1, 1)

    # Irregular polygon
    polygon = [0.5, 0.2, 1.5, 0.8, 1.2, 1.3, 0.3, 0.9]
    result = polygon_to_rect(polygon)
    assert result == (0.3, 0.2, 1.5, 1.3)


def test_azure_inches_to_pymupdf():
    # Test coordinate conversion
    rect_inches = (0, 0, 1, 1)  # bottom-left origin
    page_height_pts = 792  # 11 inches * 72
    result = azure_inches_to_pymupdf(rect_inches, page_height_pts)
    # x0=0*72=0, y0=792-(1*72)=720, x1=72, y1=792-0=792
    expected = pymupdf.Rect(0, 720, 72, 792)
    assert result == expected


if __name__ == "__main__":
    pytest.main([__file__])