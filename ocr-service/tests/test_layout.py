from app.layout import build_blocks, detect_language, dominant_direction, script_counts
from fakes import line


def texts(blocks):
    return [block.text for block in blocks]


def test_rtl_row_is_read_right_to_left():
    boxes = [line("سوم", 100, 100, 300, 130), line("اول", 700, 100, 900, 130), line("دوم", 400, 100, 600, 130)]
    blocks = build_blocks(boxes, 1000, "rtl")
    assert texts(blocks) == ["اول دوم سوم"]
    assert blocks[0].direction == "rtl"


def test_ltr_row_is_read_left_to_right_regardless_of_input_order():
    boxes = [line("three", 700, 100, 900, 130), line("one", 100, 100, 300, 130), line("two", 400, 100, 600, 130)]
    assert texts(build_blocks(boxes, 1000, "ltr")) == ["one two three"]


def test_rows_are_ordered_top_to_bottom():
    boxes = [line("second", 100, 200, 400, 230), line("first", 100, 100, 400, 130)]
    assert texts(build_blocks(boxes, 1000, "ltr")) == ["first", "second"]


def test_mixed_page_chooses_direction_per_row():
    boxes = [line("Chapter one", 100, 100, 400, 130), line("یہ ایک کتاب ہے", 600, 200, 900, 230),
             line("اردو", 300, 200, 500, 230)]
    blocks = build_blocks(boxes, 1000, None)
    assert blocks[0].rows[0].direction == "ltr"
    assert blocks[-1].rows[-1].direction == "rtl"
    assert "یہ ایک کتاب ہے اردو" in blocks[-1].text


def test_two_columns_are_not_interleaved_ltr_and_rtl():
    left = [line(f"L{i}", 50, 100 + 50 * i, 450, 130 + 50 * i) for i in range(4)]
    right = [line(f"R{i}", 550, 100 + 50 * i, 950, 130 + 50 * i) for i in range(4)]
    ltr = " ".join(b.text.replace("\n", " ") for b in build_blocks(left + right, 1000, "ltr"))
    rtl = " ".join(b.text.replace("\n", " ") for b in build_blocks(left + right, 1000, "rtl"))
    assert ltr == "L0 L1 L2 L3 R0 R1 R2 R3"
    assert rtl == "R0 R1 R2 R3 L0 L1 L2 L3"


def test_paragraph_breaks_on_large_vertical_gaps():
    boxes = [line("a", 100, 100, 600, 130), line("b", 100, 140, 600, 170), line("c", 100, 260, 600, 290)]
    blocks = build_blocks(boxes, 1000, "ltr")
    assert texts(blocks) == ["a\nb", "c"]


def test_large_short_line_is_a_heading():
    boxes = [line("The Water Cycle", 100, 50, 700, 110), line("Water moves around", 100, 160, 800, 190),
             line("the earth in a cycle.", 100, 200, 800, 230), line("It rises as vapour.", 100, 240, 800, 270)]
    blocks = build_blocks(boxes, 1000, "ltr")
    assert blocks[0].role == "heading" and blocks[0].text == "The Water Cycle"
    assert blocks[1].role == "paragraph"


def test_empty_input_gives_no_blocks():
    assert build_blocks([], 1000, None) == []
    assert build_blocks([line("   ", 1, 1, 10, 10)], 1000, None) == []


def test_script_detection():
    assert detect_language("This is a book about water") == "en"
    assert detect_language("یہ ایک کتاب ہے۔ میں اسکول جاتا ہوں") == "ur"
    assert detect_language("زه ښوونځي ته ځم") == "ps"
    assert detect_language("کتاب") == "ar"
    assert detect_language("This is کتاب book") == "mixed"
    assert detect_language("12345 !!") == "unknown"
    assert script_counts("abc کتاب") == (3, 4)
    assert dominant_direction("کتاب book کتاب") == "rtl"
    assert dominant_direction("") == "ltr"