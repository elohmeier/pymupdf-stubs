from typing import TYPE_CHECKING, assert_type


def test_drawing_item_narrowing() -> None:
    import pymupdf

    def _assert_narrow(item: pymupdf.DrawingItem) -> None:
        if item[0] == "l":
            assert_type(item, pymupdf.DrawingLineItem)
        elif item[0] == "c":
            assert_type(item, pymupdf.DrawingCurveItem)
        elif item[0] == "re":
            assert_type(item, pymupdf.DrawingRectItem)
        else:
            assert_type(item, pymupdf.DrawingQuadItem)

    _assert_narrow(("l", pymupdf.Point(), pymupdf.Point()))
    _assert_narrow(
        ("c", pymupdf.Point(), pymupdf.Point(), pymupdf.Point(), pymupdf.Point())
    )
    _assert_narrow(("re", pymupdf.Rect(), 1))
    _assert_narrow(("qu", pymupdf.Quad()))


def test_get_drawings_usage_pattern() -> None:
    import pymupdf

    doc = pymupdf.Document()
    page = doc[0]

    min_line_len = 10.0
    h_lines: list[float] = []
    v_lines: list[float] = []
    header_fill_y0: float | None = None

    for path in page.get_drawings():
        fill = path.get("fill")
        items = path.get("items")
        if not items:
            continue
        for item in items:
            if item[0] == "l":
                assert_type(item, pymupdf.DrawingLineItem)
                p1, p2 = item[1], item[2]
                length = ((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2) ** 0.5
                if length < min_line_len:
                    continue
                if abs(p1.y - p2.y) < 2:
                    h_lines.append((p1.y + p2.y) / 2)
                elif abs(p1.x - p2.x) < 2:
                    v_lines.append((p1.x + p2.x) / 2)
            elif item[0] == "re":
                assert_type(item, pymupdf.DrawingRectItem)
                r = item[1]
                w = abs(r.x1 - r.x0)
                h = abs(r.y1 - r.y0)
                if fill and w > 100 and h > 10:
                    header_fill_y0 = r.y0

    assert_type(h_lines, list[float])
    assert_type(v_lines, list[float])
    assert_type(header_fill_y0, float | None)


def test_old():
    import fitz

    doc = fitz.Document()
    page = doc[0]
    page.draw_rect(fitz.Rect([1, 2, 3, 4]))
    drawings = page.get_drawings()
    for drawing in drawings:
        print(drawing.get("type"))

    fdr = page.find_tables()
    tbl = fdr.tables[0]
    print(tbl.bbox)


def test_new():
    import pymupdf

    doc = pymupdf.Document()
    page = doc[0]
    page_by_chapter = doc[(0, 0)]
    page_slice = doc[:1]
    page.draw_rect(pymupdf.Rect([1, 2, 3, 4]))
    drawings: list[pymupdf.DrawingPathDict] = page.get_drawings()
    for drawing in drawings:
        print(drawing.get("type"))
    drawings_extended: list[pymupdf.DrawingDict] = page.get_drawings(extended=True)
    for drawing in drawings_extended:
        print(drawing.get("type"))
    assert_type(page.get_drawings(), list[pymupdf.DrawingPathDict])
    assert_type(page.get_drawings(extended=False), list[pymupdf.DrawingPathDict])
    assert_type(page.get_drawings(extended=True), list[pymupdf.DrawingDict])
    assert_type(page_by_chapter, pymupdf.Page)
    assert_type(page_slice, list[pymupdf.Page])
    assert_type(doc.load_page(0), pymupdf.Page)
    assert_type(doc.load_page((0, 0)), pymupdf.Page)

    fdr = page.find_tables()
    tbl = fdr.tables[0]
    print(tbl.bbox)

    # Pixmap constructor/property typing coverage.
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 2, 2), False)
    mask = pymupdf.Pixmap(None, pix)
    pix2 = pymupdf.Pixmap(pix, 0)
    pix2.set_dpi(72, 72)
    print(
        mask.alpha,
        pix2.is_monochrome,
        pix2.is_unicolor,
        len(pix2.samples_mv),
        pix2.samples_ptr,
    )

    if TYPE_CHECKING:
        pymupdf.Pixmap(b"fake-image-bytes")

    # paper_rect / paper_size (issue #4)
    assert_type(pymupdf.paper_rect("A4"), pymupdf.Rect)
    assert_type(pymupdf.paper_size("letter"), tuple[int, int])

    # show_pdf_page (issue #3)
    src_doc = pymupdf.Document()
    xref = page.show_pdf_page(pymupdf.Rect(0, 0, 100, 100), src_doc, pno=0)
    assert_type(xref, int)

    # xref_object and Page.xref
    assert_type(page.xref, int)
    obj_str = doc.xref_object(page.xref)
    assert_type(obj_str, str)

    textpage = page.get_textpage(flags=0, matrix=pymupdf.Identity)
    assert_type(textpage, pymupdf.TextPage)
    assert_type(page.get_text(), str)
    assert_type(page.get_text("html"), str)
    assert_type(page.get_text("dict"), pymupdf.TextPageDict)
    assert_type(page.get_text("rawdict"), pymupdf.TextPageRawDict)
    assert_type(page.get_text("words"), list[pymupdf.TextWord])
    assert_type(page.get_text("blocks"), list[pymupdf.TextBlock])
    assert_type(doc.get_page_text(0), str)
    assert_type(doc.get_page_text(0, "dict"), pymupdf.TextPageDict)
    assert_type(doc.get_page_text(0, "rawdict"), pymupdf.TextPageRawDict)
    assert_type(doc.get_page_text(0, "words"), list[pymupdf.TextWord])
    assert_type(doc.get_page_text(0, "blocks"), list[pymupdf.TextBlock])
    assert_type(textpage.extractDICT(), pymupdf.TextPageDict)
    assert_type(textpage.extractRAWDICT(), pymupdf.TextPageRawDict)
    assert_type(textpage.extractTextbox(pymupdf.Rect(0, 0, 10, 10)), str)
    assert_type(
        textpage.extractSelection(pymupdf.Point(0, 0), pymupdf.Point(1, 1)), str
    )
    assert_type(textpage.poolsize(), int)

    # 1.27 additions
    doc.repair()
    doc.save("out.pdf", raise_on_repair=True)
    assert_type(doc.write(raise_on_repair=True), bytes)

    annot = page.add_redact_annot(pymupdf.Rect(0, 0, 10, 10))
    assert_type(bool(annot), bool)

    assert_type(pymupdf.TEXT_FUZZY_VECTORS, int)

    # Document methods (moved from utils.py)
    assert_type(doc.get_toc(), list)
    assert_type(doc.has_annots(), bool)
    assert_type(doc.has_links(), bool)
    assert_type(doc.get_page_labels(), list)
    assert_type(doc.get_page_numbers("1"), list[int])
    select_result = doc.select([0])
    assert_type(select_result, None)
    doc.set_metadata({"title": "test"})
    doc.set_page_labels([])
    assert_type(doc.set_toc([]), int)
    assert_type(doc.subset_fonts(), int | None)
    for p in doc.pages():
        assert_type(p, pymupdf.Page)
        assert_type(p.mediabox, pymupdf.Rect)
        assert_type(p.mediabox_size, pymupdf.Point)
        assert_type(p.cropbox, pymupdf.Rect)
        assert_type(p.cropbox_position, pymupdf.Point)
        assert_type(p.bleedbox, pymupdf.Rect)
        assert_type(p.trimbox, pymupdf.Rect)

    table_finder = page.find_tables()
    table = table_finder.tables[0]
    assert_type(table.header.bbox, tuple[float, float, float, float])
    assert_type(table.header.names, list[str])
    assert_type(table.header.external, bool)

    # 1.28: Archive
    arch = pymupdf.Archive()
    assert_type(arch.entry_list, list[dict[str, object]])
    assert_type(arch.has_entry("name"), bool)
    assert_type(arch.read_entry("name"), bytes)
    assert_type(arch.add(b"data", "path"), None)

    # 1.28: apply_css
    assert_type(doc.apply_css("body {}"), None)
    assert_type(doc.apply_css("body {}", append=False), None)

    # 1.28: Document archive parameter
    assert_type(pymupdf.Document(archive=pymupdf.Archive()), pymupdf.Document)

    # 1.28.2: reproducible save
    doc.save("out.pdf", reproducible=True)
    assert_type(doc.write(reproducible=True), bytes)

    # Document.save parameters that match the runtime names
    doc.save(filename="out.pdf", appearance=True, preserve_metadata=0)
    doc.save("out.pdf", compression_effort=5)

    # 1.28.2: find_tables options and Table.to_html
    from pymupdf.table import SpanCell, TableFinder, TableHeader

    refined = page.find_tables(
        use_layout=False,
        union=True,
        refine=True,
        add_boxes=[pymupdf.Rect(0, 0, 10, 10)],
        paths=page.get_drawings(),
    )
    assert_type(refined, TableFinder)
    refined_table = refined.tables[0]
    assert_type(refined_table.to_html(), str)
    assert_type(refined_table.placements, list[list[SpanCell]] | None)
    assert_type(refined_table.header_rows, int)
    assert_type(refined_table.section_rows, tuple[int, ...])

    # TableHeader is assignable, and its constructor matches the runtime
    refined_table.header = TableHeader((0, 0, 1, 1), [(0, 0, 1, 1)], ["a"], False)

    # 2.0: Pixmap.flip_rotate
    assert_type(pix.flip_rotate(pymupdf.Pixmap.ROTATE_90), pymupdf.Pixmap)
    pix.flip_rotate(pymupdf.Pixmap.ROTATE_270)
    pix.flip_rotate(pymupdf.Pixmap.ROTATE_180)
    pix.flip_rotate(pymupdf.Pixmap.FLIP_LEFT_RIGHT)
    pix.flip_rotate(pymupdf.Pixmap.FLIP_TOP_BOTTOM)

    # 2.0: repair_flat_rbgs
    assert_type(page.repair_flat_rbgs(), None)


def test_upstream_alignment() -> None:
    import pymupdf
    from pymupdf.table import TableRow

    doc = pymupdf.open(None, b"%PDF-1.7", "pdf")
    page = doc[0]

    # draw_* follow the runtime parameter order and return the last point
    assert_type(page.draw_line((0, 0), (1, 1), (1, 0, 0), "[3] 0", 2), pymupdf.Point)
    assert_type(
        page.draw_rect((0, 0, 1, 1), (0,), None, None, 1, radius=0.1), pymupdf.Point
    )
    page.draw_circle((5, 5), 2, (0,), None, None)
    page.draw_sector((0, 0), (1, 1), 90, fullSector=False)
    page.draw_polyline([(0, 0), (1, 1)], closePath=True)

    assert_type(page.insert_text((0, 0), ["a", "b"], lineheight=1.2, set_simple=1), int)
    assert_type(page.insert_textbox((0, 0, 9, 9), "a", lineheight=1.2), float)

    textpage = page.get_textpage()
    assert_type(textpage.search("a"), list[pymupdf.Quad])
    assert_type(textpage.search("a", quads=False), list[pymupdf.Rect])
    assert_type(textpage.search("a", 0, 0), list[pymupdf.Rect])

    rect = pymupdf.Rect(0, 0, 1, 1)
    assert_type(rect.irect, pymupdf.IRect)
    assert_type(rect.is_valid, bool)
    assert_type(rect.intersect(r=(0, 0, 1, 1)), pymupdf.Rect)
    assert_type(pymupdf.IRect(0, 0, 1, 1) | pymupdf.IRect(1, 1, 2, 2), pymupdf.IRect)
    assert_type(pymupdf.Matrix(1, 1).prerotate(90).prescale(2, 2), pymupdf.Matrix)
    assert_type(page.get_pixmap().irect, tuple[int, int, int, int])
    assert_type(pymupdf.IRect(0, 0, 1, 1).quad.rect, pymupdf.Rect)

    assert_type(doc.name, str | None)
    assert_type(doc.tobytes(garbage=3, deflate=True), bytes)
    doc.insert_pdf(pymupdf.open(), from_page=0, widgets=False, join_duplicates=True)
    page.apply_redactions(graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED)
    page.add_redact_annot(rect, fill=False, text_color=None)

    table = page.find_tables()[0]
    assert_type(table, pymupdf.table.Table)
    assert_type(table.to_markdown(clean=True), str)
    assert_type(table.row_count, int)
    assert_type(table.page, pymupdf.Page)
    row: TableRow = table.rows[0]
    assert_type(row.cells, list[tuple[float, float, float, float] | None])


def test_documented_constants() -> None:
    from typing import Literal

    import pymupdf

    # One constant from each group of the PyMuPDF "Constants and Enumerations" page
    assert_type(pymupdf.CS_RGB, Literal[1])
    assert_type(pymupdf.PDF_PERM_PRINT, Literal[4])
    assert_type(pymupdf.PDF_OC_TOGGLE, Literal[1])
    assert_type(pymupdf.PDF_ENCRYPT_AES_256, Literal[5])
    assert_type(pymupdf.TEXT_ALIGN_JUSTIFY, Literal[3])
    assert_type(pymupdf.TEXT_FONT_BOLD, Literal[16])
    assert_type(pymupdf.TEXT_DEHYPHENATE, Literal[16])
    assert_type(pymupdf.TEXTFLAGS_TEXT, Literal[195])
    assert_type(pymupdf.LINK_URI, Literal[2])
    assert_type(pymupdf.LINK_FLAG_R_IS_ZOOM, Literal[64])
    assert_type(pymupdf.PDF_ANNOT_UNKNOWN, Literal[-1])
    assert_type(pymupdf.PDF_ANNOT_IS_LOCKED, Literal[128])
    assert_type(pymupdf.PDF_ANNOT_LE_SLASH, Literal[9])
    assert_type(pymupdf.PDF_WIDGET_TYPE_TEXT, Literal[7])
    assert_type(pymupdf.PDF_WIDGET_TX_FORMAT_DATE, Literal[3])
    assert_type(pymupdf.PDF_FIELD_IS_REQUIRED, Literal[2])
    assert_type(pymupdf.PDF_TX_FIELD_IS_MULTILINE, Literal[4096])
    assert_type(pymupdf.PDF_BTN_FIELD_IS_RADIO, Literal[32768])
    assert_type(pymupdf.PDF_CH_FIELD_IS_COMBO, Literal[131072])
    assert_type(pymupdf.PDF_BM_Multiply, Literal["Multiply"])
    assert_type(pymupdf.STAMP_Draft, Literal[13])

    assert_type(pymupdf.csGRAY, pymupdf.Colorspace)
    assert_type(pymupdf.csCMYK, pymupdf.Colorspace)
    assert_type(pymupdf.Base14_fontnames, tuple[str, ...])

    # The version values change with each release, so they have no literal type
    assert_type(pymupdf.pymupdf_version, str)
    assert_type(pymupdf.pymupdf_version_tuple, tuple[int, ...])
    assert_type(pymupdf.version, tuple[str, str, None])
