import collections.abc
import types
from collections.abc import Iterator, Sequence
from io import BufferedReader, BytesIO
from pathlib import Path
from typing import Any, Final, Literal, TypedDict, overload

from .table import TableFinder

# These constants come from https://pymupdf.readthedocs.io/en/latest/vars.html, except
# PDF_REDACT_*, which that page does not list.
PDF_ENCRYPT_KEEP: Final = 0
PDF_ENCRYPT_NONE: Final = 1
PDF_ENCRYPT_RC4_40: Final = 2
PDF_ENCRYPT_RC4_128: Final = 3
PDF_ENCRYPT_AES_128: Final = 4
PDF_ENCRYPT_AES_256: Final = 5
PDF_ENCRYPT_UNKNOWN: Final = 6
PDF_REDACT_IMAGE_NONE: Final = 0
PDF_REDACT_IMAGE_REMOVE: Final = 1
PDF_REDACT_IMAGE_PIXELS: Final = 2
PDF_REDACT_IMAGE_REMOVE_UNLESS_INVISIBLE: Final = 3
PDF_REDACT_LINE_ART_NONE: Final = 0
PDF_REDACT_LINE_ART_REMOVE_IF_COVERED: Final = 1
PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED: Final = 2
PDF_REDACT_TEXT_REMOVE: Final = 0
PDF_REDACT_TEXT_NONE: Final = 1
PDF_REDACT_TEXT_REMOVE_INVISIBLE: Final = 2
TEXT_ALIGN_LEFT: Final = 0
TEXT_ALIGN_CENTER: Final = 1
TEXT_ALIGN_RIGHT: Final = 2
TEXT_ALIGN_JUSTIFY: Final = 3
TEXT_FONT_SUPERSCRIPT: Final = 1
TEXT_FONT_ITALIC: Final = 2
TEXT_FONT_SERIFED: Final = 4
TEXT_FONT_MONOSPACED: Final = 8
TEXT_FONT_BOLD: Final = 16
TEXT_PRESERVE_LIGATURES: Final = 1
TEXT_PRESERVE_WHITESPACE: Final = 2
TEXT_PRESERVE_IMAGES: Final = 4
TEXT_INHIBIT_SPACES: Final = 8
TEXT_DEHYPHENATE: Final = 16
TEXT_PRESERVE_SPANS: Final = 32
TEXT_CLIP: Final = 64
TEXT_MEDIABOX_CLIP: Final = 64
TEXT_USE_CID_FOR_UNKNOWN_UNICODE: Final = 128
TEXT_COLLECT_STRUCTURE: Final = 256
TEXT_ACCURATE_BBOXES: Final = 512
TEXT_COLLECT_VECTORS: Final = 1024
TEXT_IGNORE_ACTUALTEXT: Final = 2048
TEXT_SEGMENT: Final = 4096
TEXT_COLLECT_STYLES: Final = 32768
TEXT_LAZY_VECTORS: Final = 1048576
# PyMuPDF 1.27.1 does not have this flag. If the minimum version becomes 1.27.2,
# change the type to `Final = 2097152`, like the other flags.
TEXT_FUZZY_VECTORS: int
TEXTFLAGS_TEXT: Final = 195
TEXTFLAGS_WORDS: Final = 195
TEXTFLAGS_BLOCKS: Final = 195
TEXTFLAGS_DICT: Final = 199
TEXTFLAGS_RAWDICT: Final = 199
TEXTFLAGS_HTML: Final = 199
TEXTFLAGS_XHTML: Final = 199
TEXTFLAGS_XML: Final = 195
TEXTFLAGS_SEARCH: Final = 210
CS_RGB: Final = 1
CS_GRAY: Final = 2
CS_CMYK: Final = 3
PDF_PERM_PRINT: Final = 4
PDF_PERM_MODIFY: Final = 8
PDF_PERM_COPY: Final = 16
PDF_PERM_ANNOTATE: Final = 32
PDF_PERM_FORM: Final = 256
PDF_PERM_ACCESSIBILITY: Final = 512
PDF_PERM_ASSEMBLE: Final = 1024
PDF_PERM_PRINT_HQ: Final = 2048
PDF_OC_ON: Final = 0
PDF_OC_TOGGLE: Final = 1
PDF_OC_OFF: Final = 2
LINK_NONE: Final = 0
LINK_GOTO: Final = 1
LINK_URI: Final = 2
LINK_LAUNCH: Final = 3
LINK_NAMED: Final = 4
LINK_GOTOR: Final = 5
LINK_FLAG_L_VALID: Final = 1
LINK_FLAG_T_VALID: Final = 2
LINK_FLAG_R_VALID: Final = 4
LINK_FLAG_B_VALID: Final = 8
LINK_FLAG_FIT_H: Final = 16
LINK_FLAG_FIT_V: Final = 32
LINK_FLAG_R_IS_ZOOM: Final = 64
PDF_ANNOT_TEXT: Final = 0
PDF_ANNOT_LINK: Final = 1
PDF_ANNOT_FREE_TEXT: Final = 2
PDF_ANNOT_LINE: Final = 3
PDF_ANNOT_SQUARE: Final = 4
PDF_ANNOT_CIRCLE: Final = 5
PDF_ANNOT_POLYGON: Final = 6
PDF_ANNOT_POLY_LINE: Final = 7
PDF_ANNOT_HIGHLIGHT: Final = 8
PDF_ANNOT_UNDERLINE: Final = 9
PDF_ANNOT_SQUIGGLY: Final = 10
PDF_ANNOT_STRIKE_OUT: Final = 11
PDF_ANNOT_REDACT: Final = 12
PDF_ANNOT_STAMP: Final = 13
PDF_ANNOT_CARET: Final = 14
PDF_ANNOT_INK: Final = 15
PDF_ANNOT_POPUP: Final = 16
PDF_ANNOT_FILE_ATTACHMENT: Final = 17
PDF_ANNOT_SOUND: Final = 18
PDF_ANNOT_MOVIE: Final = 19
PDF_ANNOT_RICH_MEDIA: Final = 20
PDF_ANNOT_WIDGET: Final = 21
PDF_ANNOT_SCREEN: Final = 22
PDF_ANNOT_PRINTER_MARK: Final = 23
PDF_ANNOT_TRAP_NET: Final = 24
PDF_ANNOT_WATERMARK: Final = 25
PDF_ANNOT_3D: Final = 26
PDF_ANNOT_PROJECTION: Final = 27
PDF_ANNOT_UNKNOWN: Final = -1
PDF_ANNOT_IS_INVISIBLE: Final = 1
PDF_ANNOT_IS_HIDDEN: Final = 2
PDF_ANNOT_IS_PRINT: Final = 4
PDF_ANNOT_IS_NO_ZOOM: Final = 8
PDF_ANNOT_IS_NO_ROTATE: Final = 16
PDF_ANNOT_IS_NO_VIEW: Final = 32
PDF_ANNOT_IS_READ_ONLY: Final = 64
PDF_ANNOT_IS_LOCKED: Final = 128
PDF_ANNOT_IS_TOGGLE_NO_VIEW: Final = 256
PDF_ANNOT_IS_LOCKED_CONTENTS: Final = 512
PDF_ANNOT_LE_NONE: Final = 0
PDF_ANNOT_LE_SQUARE: Final = 1
PDF_ANNOT_LE_CIRCLE: Final = 2
PDF_ANNOT_LE_DIAMOND: Final = 3
PDF_ANNOT_LE_OPEN_ARROW: Final = 4
PDF_ANNOT_LE_CLOSED_ARROW: Final = 5
PDF_ANNOT_LE_BUTT: Final = 6
PDF_ANNOT_LE_R_OPEN_ARROW: Final = 7
PDF_ANNOT_LE_R_CLOSED_ARROW: Final = 8
PDF_ANNOT_LE_SLASH: Final = 9
PDF_WIDGET_TYPE_UNKNOWN: Final = 0
PDF_WIDGET_TYPE_BUTTON: Final = 1
PDF_WIDGET_TYPE_CHECKBOX: Final = 2
PDF_WIDGET_TYPE_COMBOBOX: Final = 3
PDF_WIDGET_TYPE_LISTBOX: Final = 4
PDF_WIDGET_TYPE_RADIOBUTTON: Final = 5
PDF_WIDGET_TYPE_SIGNATURE: Final = 6
PDF_WIDGET_TYPE_TEXT: Final = 7
PDF_WIDGET_TX_FORMAT_NONE: Final = 0
PDF_WIDGET_TX_FORMAT_NUMBER: Final = 1
PDF_WIDGET_TX_FORMAT_SPECIAL: Final = 2
PDF_WIDGET_TX_FORMAT_DATE: Final = 3
PDF_WIDGET_TX_FORMAT_TIME: Final = 4
PDF_FIELD_IS_READ_ONLY: Final = 1
PDF_FIELD_IS_REQUIRED: Final = 2
PDF_FIELD_IS_NO_EXPORT: Final = 4
PDF_TX_FIELD_IS_MULTILINE: Final = 4096
PDF_TX_FIELD_IS_PASSWORD: Final = 8192
PDF_TX_FIELD_IS_FILE_SELECT: Final = 1048576
PDF_TX_FIELD_IS_DO_NOT_SPELL_CHECK: Final = 4194304
PDF_TX_FIELD_IS_DO_NOT_SCROLL: Final = 8388608
PDF_TX_FIELD_IS_COMB: Final = 16777216
PDF_TX_FIELD_IS_RICH_TEXT: Final = 33554432
PDF_BTN_FIELD_IS_NO_TOGGLE_TO_OFF: Final = 16384
PDF_BTN_FIELD_IS_RADIO: Final = 32768
PDF_BTN_FIELD_IS_PUSHBUTTON: Final = 65536
PDF_BTN_FIELD_IS_RADIOS_IN_UNISON: Final = 33554432
PDF_CH_FIELD_IS_COMBO: Final = 131072
PDF_CH_FIELD_IS_EDIT: Final = 262144
PDF_CH_FIELD_IS_SORT: Final = 524288
PDF_CH_FIELD_IS_MULTI_SELECT: Final = 2097152
PDF_CH_FIELD_IS_DO_NOT_SPELL_CHECK: Final = 4194304
# The docs page gives 1 << 26, but the runtime value is 1 << 25.
PDF_CH_FIELD_IS_COMMIT_ON_SEL_CHANGE: Final = 33554432
PDF_BM_Color: Final = "Color"
PDF_BM_ColorBurn: Final = "ColorBurn"
PDF_BM_ColorDodge: Final = "ColorDodge"
PDF_BM_Darken: Final = "Darken"
PDF_BM_Difference: Final = "Difference"
PDF_BM_Exclusion: Final = "Exclusion"
PDF_BM_HardLight: Final = "HardLight"
PDF_BM_Hue: Final = "Hue"
PDF_BM_Lighten: Final = "Lighten"
PDF_BM_Luminosity: Final = "Luminosity"
PDF_BM_Multiply: Final = "Multiply"
PDF_BM_Normal: Final = "Normal"
PDF_BM_Overlay: Final = "Overlay"
PDF_BM_Saturation: Final = "Saturation"
PDF_BM_Screen: Final = "Screen"
PDF_BM_SoftLight: Final = "Softlight"
STAMP_Approved: Final = 0
STAMP_AsIs: Final = 1
STAMP_Confidential: Final = 2
STAMP_Departmental: Final = 3
STAMP_Experimental: Final = 4
STAMP_Expired: Final = 5
STAMP_Final: Final = 6
STAMP_ForComment: Final = 7
STAMP_ForPublicRelease: Final = 8
STAMP_NotApproved: Final = 9
STAMP_NotForPublicRelease: Final = 10
STAMP_Sold: Final = 11
STAMP_TopSecret: Final = 12
STAMP_Draft: Final = 13
mupdf_version: str
mupdf_version_tuple: tuple[int, ...]
pymupdf_version: str
pymupdf_version_tuple: tuple[int, ...]
pymupdf_date: None
version: tuple[str, str, None]
VersionBind: str
VersionFitz: str
VersionDate: None

class Colorspace:
    @property
    def n(self) -> int: ...

csRGB: Colorspace
csGRAY: Colorspace
csCMYK: Colorspace
# The docs page calls this Base14_Fonts, but that name does not exist at run time.
Base14_fontnames: tuple[str, ...]

class Quad:
    def __init__(
        self,
        *args: Any,
        ul: PointLike | None = None,
        ur: PointLike | None = None,
        ll: PointLike | None = None,
        lr: PointLike | None = None,
    ) -> None: ...
    @property
    def rect(self) -> Rect: ...

class Pixmap:
    ROTATE_90: Final = 1
    ROTATE_270: Final = 2
    ROTATE_180: Final = 3
    FLIP_LEFT_RIGHT: Final = 4
    FLIP_TOP_BOTTOM: Final = 5
    @overload
    def __init__(
        self,
        colorspace: Colorspace,
        irect: IRect | Rect | tuple[int | float, int | float, int | float, int | float],
        alpha: bool = False,
    ) -> None: ...
    @overload
    def __init__(self, colorspace: Colorspace | None, source: Pixmap) -> None: ...
    @overload
    def __init__(self, source: Pixmap, mask: Pixmap) -> None: ...
    @overload
    def __init__(
        self,
        source: Pixmap,
        width: int | float,
        height: int | float,
        clip: IRect
        | Rect
        | tuple[int | float, int | float, int | float, int | float]
        | None = None,
    ) -> None: ...
    @overload
    def __init__(self, source: Pixmap, alpha: int | bool = 1) -> None: ...
    @overload
    def __init__(self, filename: str | Path) -> None: ...
    @overload
    def __init__(self, stream: bytes | bytearray | BytesIO) -> None: ...
    @overload
    def __init__(
        self,
        colorspace: Colorspace,
        width: int,
        height: int,
        samples: bytes | bytearray | BytesIO,
        alpha: int | bool,
    ) -> None: ...
    @overload
    def __init__(self, doc: Document, xref: int) -> None: ...
    @property
    def width(self) -> int: ...
    @property
    def w(self) -> int: ...
    @property
    def height(self) -> int: ...
    @property
    def h(self) -> int: ...
    @property
    def irect(self) -> tuple[int, int, int, int]: ...
    @property
    def colorspace(self) -> Colorspace | None: ...
    @property
    def n(self) -> int: ...
    @property
    def alpha(self) -> bool: ...
    @property
    def is_monochrome(self) -> bool: ...
    @property
    def is_unicolor(self) -> bool: ...
    @property
    def samples(self) -> bytes: ...
    @property
    def samples_mv(self) -> memoryview: ...
    @property
    def samples_ptr(self) -> int: ...
    def set_dpi(self, xres: int, yres: int) -> None: ...
    def tobytes(self, output: str = "png", jpg_quality: int = 95) -> bytes: ...
    def pil_tobytes(self, *args, unmultiply: bool = False, **kwargs) -> bytes: ...
    def pil_image(self) -> Any: ...
    def pil_save(self, *args, unmultiply: bool = False, **kwargs) -> None: ...
    def flip_rotate(self, mode: int) -> Pixmap: ...

class Point:
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(self, x: float, y: float) -> None: ...
    @overload
    def __init__(self, point: Point) -> None: ...
    @overload
    def __init__(self, sequence: tuple[float, float] | list[float]) -> None: ...
    def distance_to(self, x: Point | Rect, unit: str = "px") -> float: ...
    def norm(self) -> float: ...
    def transform(self, m: Matrix) -> Point: ...
    @property
    def unit(self) -> Point: ...
    @property
    def abs_unit(self) -> Point: ...
    @property
    def x(self) -> float: ...
    @property
    def y(self) -> float: ...
    def __iter__(self) -> Iterator[float]: ...

class Matrix:
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(self, zoom_x: float, zoom_y: float) -> None: ...
    @overload
    def __init__(self, shear_x: float, shear_y: float, _: int) -> None: ...
    @overload
    def __init__(
        self, a: float, b: float, c: float, d: float, e: float, f: float
    ) -> None: ...
    @overload
    def __init__(self, matrix: Matrix | IdentityMatrix) -> None: ...
    @overload
    def __init__(self, degree: float) -> None: ...
    @overload
    def __init__(self, sequence: Sequence[float]) -> None: ...
    def norm(self) -> float: ...
    def prerotate(self, theta: float) -> Matrix: ...
    def prescale(self, sx: float, sy: float) -> Matrix: ...
    def preshear(self, h: float, v: float) -> Matrix: ...
    def pretranslate(self, tx: float, ty: float) -> Matrix: ...
    def concat(self, one: Matrix, two: Matrix) -> Matrix: ...
    def invert(self, src: Matrix | None = None) -> int: ...
    @property
    def a(self) -> float: ...
    @property
    def b(self) -> float: ...
    @property
    def c(self) -> float: ...
    @property
    def d(self) -> float: ...
    @property
    def e(self) -> float: ...
    @property
    def f(self) -> float: ...
    @property
    def is_rectilinear(self) -> bool: ...
    def __iter__(self) -> Iterator[float]: ...

class IdentityMatrix(Matrix):
    def __init__(self) -> None: ...

Identity: IdentityMatrix

class Rect:
    @property
    def irect(self) -> IRect: ...
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(
        self, x0: int | float, y0: int | float, x1: int | float, y1: int | float
    ) -> None: ...
    @overload
    def __init__(
        self,
        rect: Rect
        | IRect
        | tuple[int | float, int | float, int | float, int | float]
        | Sequence[int | float],
    ) -> None: ...
    @overload
    def __init__(self, p1: Point, p2: Point) -> None: ...
    def get_area(self, unit: str = "px") -> float: ...
    def intersect(self, r: RectLike) -> Rect: ...
    def intersects(self, x: RectLike) -> bool: ...
    def include_rect(self, r: RectLike) -> Rect: ...
    def contains(self, x: IRect | Rect | Point | float) -> bool: ...
    def __iter__(self) -> Iterator[float]: ...
    def __truediv__(self, other: float | Matrix) -> Rect: ...
    def __mul__(self, other: float | Matrix) -> Rect: ...
    def __or__(self, other: Rect) -> Rect: ...
    def __add__(self, other: IRect | Rect) -> Rect: ...
    def __sub__(self, other: IRect | Rect) -> Rect: ...
    def __getitem__(self, index: int) -> float: ...
    def __and__(self, other: IRect | Rect) -> Rect: ...
    def transform(self, m: Matrix) -> Rect: ...
    @property
    def x0(self) -> float: ...
    @property
    def y0(self) -> float: ...
    @property
    def x1(self) -> float: ...
    @property
    def y1(self) -> float: ...
    @property
    def top_left(self) -> Point: ...
    @property
    def tl(self) -> Point: ...
    @property
    def top_right(self) -> Point: ...
    @property
    def tr(self) -> Point: ...
    @property
    def bottom_left(self) -> Point: ...
    @property
    def bl(self) -> Point: ...
    @property
    def bottom_right(self) -> Point: ...
    @property
    def br(self) -> Point: ...
    @property
    def width(self) -> float: ...
    @property
    def height(self) -> float: ...
    @property
    def is_empty(self) -> bool: ...
    @property
    def is_valid(self) -> bool: ...
    def round(self) -> IRect: ...

class IRect:
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(
        self, x0: int | float, y0: int | float, x1: int | float, y1: int | float
    ) -> None: ...
    @overload
    def __init__(
        self,
        irect: IRect
        | tuple[int | float, int | float, int | float, int | float]
        | Sequence[int | float],
    ) -> None: ...
    @overload
    def __init__(self, p1: Point, p2: Point) -> None: ...
    def get_area(self, unit: str = "px") -> float: ...
    def intersect(self, r: IRect | Rect) -> IRect: ...
    def contains(self, x: IRect | Rect | Point | int) -> bool: ...
    def intersects(self, x: RectLike) -> bool: ...
    def torect(self, r: RectLike) -> Matrix: ...
    def morph(self, p: PointLike, m: Matrix) -> Quad: ...
    def norm(self) -> float: ...
    def normalize(self) -> IRect: ...
    def __add__(self, other: IRect) -> IRect: ...
    def __or__(self, other: IRect) -> IRect: ...
    @property
    def top_left(self) -> Point: ...
    @property
    def tl(self) -> Point: ...
    @property
    def top_right(self) -> Point: ...
    @property
    def tr(self) -> Point: ...
    @property
    def bottom_left(self) -> Point: ...
    @property
    def bl(self) -> Point: ...
    @property
    def bottom_right(self) -> Point: ...
    @property
    def br(self) -> Point: ...
    @property
    def rect(self) -> Rect: ...
    @property
    def quad(self) -> Quad: ...
    @property
    def width(self) -> int: ...
    @property
    def height(self) -> int: ...
    @property
    def x0(self) -> int: ...
    @property
    def y0(self) -> int: ...
    @property
    def x1(self) -> int: ...
    @property
    def y1(self) -> int: ...
    @property
    def is_infinite(self) -> bool: ...
    @property
    def is_empty(self) -> bool: ...
    def __iter__(self) -> Iterator[int]: ...
    @property
    def is_valid(self) -> bool: ...

RectLike = (
    Rect
    | IRect
    | tuple[int | float, int | float, int | float, int | float]
    | Sequence[int | float]
)
PointLike = Point | tuple[int | float, int | float] | Sequence[int | float]
MatrixTuple = tuple[float, float, float, float, float, float]
TextBlock = tuple[float, float, float, float, str, int, int]
TextWord = tuple[float, float, float, float, str, int, int, int]

ExtractImageDict = TypedDict(
    "ExtractImageDict",
    {
        "ext": str,
        "smask": int,
        "width": int,
        "height": int,
        "colorspace": int,
        "cs-name": str,
        "xres": int,
        "yres": int,
        "image": bytes,
        "bpc": int,
        "size": int,
    },
)

class TextCharDict(TypedDict):
    origin: tuple[float, float]
    bbox: tuple[float, float, float, float]
    c: str
    synthetic: bool

class TextSpanDict(TypedDict):
    size: float
    flags: int
    bidi: int
    char_flags: int
    font: str
    color: int
    alpha: int
    ascender: float
    descender: float
    text: str
    origin: tuple[float, float]
    bbox: tuple[float, float, float, float]

class TextSpanRawDict(TypedDict):
    size: float
    flags: int
    bidi: int
    char_flags: int
    font: str
    color: int
    alpha: int
    ascender: float
    descender: float
    chars: list[TextCharDict]
    origin: tuple[float, float]
    bbox: tuple[float, float, float, float]

class TextLineDict(TypedDict):
    spans: list[TextSpanDict]
    wmode: int
    dir: tuple[float, float]
    bbox: tuple[float, float, float, float]

class TextLineRawDict(TypedDict):
    spans: list[TextSpanRawDict]
    wmode: int
    dir: tuple[float, float]
    bbox: tuple[float, float, float, float]

class TextBlockDict(TypedDict):
    number: int
    type: int
    bbox: tuple[float, float, float, float]
    lines: list[TextLineDict]

class TextImageBlockDict(TypedDict):
    number: int
    type: int
    bbox: tuple[float, float, float, float]
    width: int
    height: int
    ext: str
    colorspace: int
    xres: int
    yres: int
    bpc: int
    size: int
    image: bytes
    mask: bytes | None
    transform: MatrixTuple

class TextBlockRawDict(TypedDict):
    number: int
    type: int
    bbox: tuple[float, float, float, float]
    lines: list[TextLineRawDict]

class TextImageBlockRawDict(TypedDict):
    number: int
    type: int
    bbox: tuple[float, float, float, float]
    width: int
    height: int
    ext: str
    colorspace: int
    xres: int
    yres: int
    bpc: int
    size: int
    image: bytes
    mask: bytes | None
    transform: MatrixTuple

class TextPageDict(TypedDict):
    width: float
    height: float
    blocks: list[TextBlockDict | TextImageBlockDict]

class TextPageRawDict(TypedDict):
    width: float
    height: float
    blocks: list[TextBlockRawDict | TextImageBlockRawDict]

DrawingLineItem = tuple[Literal["l"], Point, Point]
DrawingCurveItem = tuple[Literal["c"], Point, Point, Point, Point]
DrawingRectItem = tuple[Literal["re"], Rect, int]
DrawingQuadItem = tuple[Literal["qu"], Quad]
DrawingItem = DrawingLineItem | DrawingCurveItem | DrawingRectItem | DrawingQuadItem

class DrawingPathDict(TypedDict, total=False):
    type: Literal["f", "s", "fs"]
    closePath: bool | None
    color: tuple[float, ...] | None
    dashes: str | None
    even_odd: bool | None
    fill: tuple[float, ...] | None
    items: list[DrawingItem]
    lineCap: tuple[int, int, int] | None
    lineJoin: int | None
    fill_opacity: float | None
    stroke_opacity: float | None
    rect: Rect
    layer: str | None
    level: int
    seqno: int
    width: float | None

class DrawingClipDict(TypedDict, total=False):
    type: Literal["clip"]
    closePath: bool | None
    even_odd: bool | None
    items: list[DrawingItem]
    rect: Rect
    layer: str | None
    level: int
    seqno: int
    scissor: Rect

class DrawingGroupDict(TypedDict, total=False):
    type: Literal["group"]
    rect: Rect
    layer: str | None
    level: int
    seqno: int
    isolated: bool
    knockout: bool
    blendmode: str
    opacity: float

DrawingDict = DrawingPathDict | DrawingClipDict | DrawingGroupDict

# https://pymupdf.readthedocs.io/en/latest/how-to-open-a-file.html#how-to-open-a-file
def open(
    filename: str | Path | BufferedReader | None = None,
    stream: bytes | BytesIO | None = None,
    filetype: str | None = None,
    rect: Rect | None = None,
    width: float = 0,
    height: float = 0,
    fontsize: float = 11,
    archive: Archive | None = None,
) -> Document: ...
def paper_size(s: str) -> tuple[int, int]: ...
def paper_rect(s: str) -> Rect: ...

class Archive:
    def __init__(self, *args: object) -> None: ...
    def add(self, content: object, path: str | None = None) -> None: ...
    @property
    def entry_list(self) -> list[dict[str, object]]: ...
    def has_entry(self, name: str) -> bool: ...
    def read_entry(self, name: str) -> bytes: ...

class Document:
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(
        self,
        filename: str | Path | BufferedReader | None = None,
        stream: bytes | BytesIO | None = None,
        filetype: str | None = None,
        rect: Rect | None = None,
        width: float = 0,
        height: float = 0,
        fontsize: float = 11,
        archive: Archive | None = None,
    ) -> None: ...
    def authenticate(self, password: str) -> int: ...
    def apply_css(self, css: str, append: bool = True) -> None: ...
    def insert_pdf(
        self,
        docsrc: Document,
        *,
        from_page: int = -1,
        to_page: int = -1,
        start_at: int = -1,
        rotate: int = -1,
        links: bool = True,
        annots: bool = True,
        widgets: bool = True,
        join_duplicates: bool = False,
        show_progress: int = 0,
        final: int = 1,
    ) -> None: ...
    @property
    def page_count(self) -> int: ...
    def __len__(self) -> int: ...
    def tobytes(
        self,
        garbage: int = 0,
        clean: bool = False,
        deflate: bool = False,
        deflate_images: bool = False,
        deflate_fonts: bool = False,
        incremental: bool = False,
        ascii: bool = False,
        expand: int = 0,
        linear: bool = False,
        no_new_id: bool = False,
        appearance: bool = False,
        pretty: bool = False,
        encryption: int = PDF_ENCRYPT_NONE,
        permissions: int = 4095,
        owner_pw: str | None = None,
        user_pw: str | None = None,
        preserve_metadata: int = 1,
        use_objstms: int = 0,
        compression_effort: int = 0,
        raise_on_repair: bool = False,
        reproducible: bool = False,
    ) -> bytes: ...
    def save(
        self,
        filename: str | Path | object,
        garbage: int = 0,
        clean: bool = False,
        deflate: bool = False,
        deflate_images: bool = False,
        deflate_fonts: bool = False,
        incremental: bool = False,
        ascii: bool = False,
        expand: int = 0,
        linear: bool = False,
        no_new_id: bool = False,
        appearance: bool = False,
        pretty: bool = False,
        encryption: int = PDF_ENCRYPT_NONE,
        permissions: int = 4095,
        owner_pw: str | None = None,
        user_pw: str | None = None,
        preserve_metadata: int = 1,
        use_objstms: int = 0,
        compression_effort: int = 0,
        raise_on_repair: bool = False,
        reproducible: bool = False,
    ) -> None: ...
    def repair(self) -> None: ...
    def close(self) -> None: ...
    @overload
    def __getitem__(self, index: int) -> Page: ...
    @overload
    def __getitem__(self, index: slice) -> list[Page]: ...
    @overload
    def __getitem__(self, index: tuple[int, int]) -> Page: ...
    def convert_to_pdf(
        self, from_page: int = 0, to_page: int = -1, rotate: int = 0
    ) -> bytes: ...
    def new_page(
        self, pno: int = -1, width: float = 595, height: float = 842
    ) -> Page: ...
    def __enter__(self) -> Document: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: types.TracebackType | None,
    ) -> None: ...
    def extract_image(self, xref: int) -> ExtractImageDict: ...
    def load_page(self, page_id: int | tuple[int, int]) -> Page: ...
    def reload_page(self, page: Page) -> Page: ...
    def select(self, pyliste: Sequence[int]) -> None: ...
    @property
    def needs_pass(self) -> bool: ...
    is_encrypted: bool
    @property
    def name(self) -> str | None: ...
    def write(
        self,
        garbage: int = 0,
        clean: bool = False,
        deflate: bool = False,
        deflate_images: bool = False,
        deflate_fonts: bool = False,
        incremental: bool = False,
        ascii: bool = False,
        expand: int = 0,
        linear: bool = False,
        no_new_id: bool = False,
        appearance: bool = False,
        pretty: bool = False,
        encryption: int = PDF_ENCRYPT_NONE,
        permissions: int = 4095,
        owner_pw: str | None = None,
        user_pw: str | None = None,
        preserve_metadata: int = 1,
        use_objstms: int = 0,
        compression_effort: int = 0,
        raise_on_repair: bool = False,
        reproducible: bool = False,
    ) -> bytes: ...
    def xref_object(self, xref: int, compressed: int = 0, ascii: int = 0) -> str: ...
    def scrub(
        self,
        attached_files: bool = True,
        clean_pages: bool = True,
        embedded_files: bool = True,
        hidden_text: bool = True,
        javascript: bool = True,
        metadata: bool = True,
        redactions: bool = True,
        redact_images: int = 0,
        remove_links: bool = True,
        reset_fields: bool = True,
        reset_responses: bool = True,
        thumbnails: bool = True,
        xml_metadata: bool = True,
    ) -> None: ...
    def get_char_widths(
        self, xref: int, limit: int = 256, idx: int = 0, fontdict: dict | None = None
    ) -> list: ...
    def get_oc(self, xref: int) -> int: ...
    def get_ocmd(self, xref: int) -> dict: ...
    def get_page_labels(self) -> list: ...
    def get_page_numbers(self, label: str, only_one: bool = False) -> list[int]: ...
    def get_page_pixmap(
        self,
        pno: int,
        *,
        matrix: Matrix | None = None,
        dpi: int | None = None,
        colorspace: Colorspace | None = None,
        clip: Rect | IRect | tuple[float, float, float, float] | None = None,
        alpha: bool = False,
        annots: bool = True,
    ) -> Pixmap: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["text"] = "text",
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> str: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["html", "xml", "xhtml", "json", "rawjson"],
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> str: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["dict"],
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> TextPageDict: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["rawdict"],
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> TextPageRawDict: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["words"],
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> list[TextWord]: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: Literal["blocks"],
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> list[TextBlock]: ...
    @overload
    def get_page_text(
        self,
        pno: int,
        option: str = "text",
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
    ) -> str | TextPageDict | TextPageRawDict | list[TextWord] | list[TextBlock]: ...
    def get_toc(self, simple: bool = True) -> list: ...
    def has_annots(self) -> bool: ...
    def has_links(self) -> bool: ...
    def insert_page(
        self,
        pno: int,
        text: str | list | None = None,
        fontsize: float = 11,
        width: float = 595,
        height: float = 842,
        fontname: str = "helv",
        fontfile: str | None = None,
        color: tuple[float, ...] | None = (0,),
    ) -> int: ...
    def pages(
        self,
        start: int | None = None,
        stop: int | None = None,
        step: int | None = None,
    ) -> collections.abc.Iterable[Page]: ...
    def search_page_for(
        self,
        pno: int,
        text: str,
        quads: bool = False,
        clip: Rect | IRect | tuple[float, float, float, float] | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
    ) -> list: ...
    def set_metadata(self, m: dict | None = None) -> None: ...
    def set_oc(self, xref: int, oc: int) -> None: ...
    def set_ocmd(
        self,
        xref: int = 0,
        ocgs: list | None = None,
        policy: str | None = None,
        ve: list | None = None,
    ) -> int: ...
    def set_page_labels(self, labels: list) -> None: ...
    def set_toc(self, toc: list, collapse: int = 1) -> int: ...
    def set_toc_item(
        self,
        idx: int,
        dest_dict: dict | None = None,
        kind: int | None = None,
        pno: int | None = None,
        uri: str | None = None,
        title: str | None = None,
        to: Point | tuple[float, float] | None = None,
        filename: str | None = None,
        zoom: float = 0,
    ) -> None: ...
    def subset_fonts(
        self, verbose: bool = False, fallback: bool = False
    ) -> int | None: ...

class Annot:
    def __bool__(self) -> bool: ...

class TextPage:
    def extractText(self, sort: bool = False) -> str: ...
    def extractTEXT(self, sort: bool = False) -> str: ...
    def extractBLOCKS(
        self,
    ) -> list[TextBlock]: ...
    def extractWORDS(self, delimiters: str | None = None) -> list[TextWord]: ...
    def extractHTML(self) -> str: ...
    def extractDICT(
        self, cb: Rect | None = None, sort: bool = False
    ) -> TextPageDict: ...
    def extractJSON(self, cb: Rect | None = None, sort: bool = False) -> str: ...
    def extractXHTML(self) -> str: ...
    def extractXML(self) -> str: ...
    def extractRAWDICT(
        self, cb: Rect | None = None, sort: bool = False
    ) -> TextPageRawDict: ...
    def extractRAWJSON(self, cb: Rect | None = None, sort: bool = False) -> str: ...
    def extractTextbox(self, rect: RectLike) -> str: ...
    def extractSelection(self, pointa: PointLike, pointb: PointLike) -> str: ...
    def extractIMGINFO(self, hashes: int = 0) -> list[dict[str, Any]]: ...
    def poolsize(self) -> int: ...
    @overload
    def search(
        self, needle: str, hit_max: int = 0, quads: Literal[True, 1] = 1
    ) -> list[Quad]: ...
    @overload
    def search(
        self, needle: str, hit_max: int = 0, *, quads: Literal[False, 0]
    ) -> list[Rect]: ...
    @overload
    def search(
        self, needle: str, hit_max: int, quads: Literal[False, 0]
    ) -> list[Rect]: ...
    @property
    def rect(self) -> Rect: ...

class Page:
    def get_pixmap(
        self,
        *,
        matrix: Matrix = Identity,
        dpi: int | None = None,
        colorspace: Colorspace | None = None,
        clip: RectLike | None = None,
        alpha: bool = False,
        annots: bool = True,
    ) -> Pixmap: ...
    def set_rotation(self, rotation: int) -> None: ...
    def get_textpage(
        self,
        clip: RectLike | None = None,
        flags: int = 0,
        matrix: Matrix | None = None,
    ) -> TextPage: ...
    @overload
    def get_text(
        self,
        option: Literal["text"] = "text",
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> str: ...
    @overload
    def get_text(
        self,
        option: Literal["html", "xml", "xhtml", "json", "rawjson"],
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> str: ...
    @overload
    def get_text(
        self,
        option: Literal["dict"],
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> TextPageDict: ...
    @overload
    def get_text(
        self,
        option: Literal["rawdict"],
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> TextPageRawDict: ...
    @overload
    def get_text(
        self,
        option: Literal["words"],
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> list[TextWord]: ...
    @overload
    def get_text(
        self,
        option: Literal["blocks"],
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> list[TextBlock]: ...
    @overload
    def get_text(
        self,
        option: str,
        *,
        clip: RectLike | None = None,
        flags: int | None = None,
        textpage: TextPage | None = None,
        sort: bool = False,
        delimiters: str | None = None,
    ) -> str | TextPageDict | TextPageRawDict | list[TextWord] | list[TextBlock]: ...
    def find_tables(
        self,
        *,
        clip: Rect
        | IRect
        | tuple[float | int, float | int, float | int, float | int]
        | list[float | int]
        | None = None,
        strategy: str | None = None,
        vertical_strategy: str = "lines",
        horizontal_strategy: str = "lines",
        vertical_lines: list[float] | None = None,
        horizontal_lines: list[float] | None = None,
        snap_tolerance: float = 3,
        snap_x_tolerance: float | None = None,
        snap_y_tolerance: float | None = None,
        join_tolerance: float = 3,
        join_x_tolerance: float | None = None,
        join_y_tolerance: float | None = None,
        edge_min_length: float = 3,
        min_words_vertical: float = 3,
        min_words_horizontal: float = 1,
        intersection_tolerance: float = 3,
        intersection_x_tolerance: float | None = None,
        intersection_y_tolerance: float | None = None,
        text_tolerance: float = 3,
        text_x_tolerance: float = 3,
        text_y_tolerance: float = 3,
        add_lines: Sequence[tuple[Point, Point]] | None = None,
        add_boxes: Sequence[RectLike] | None = None,
        paths: Sequence[DrawingPathDict] | None = None,
        use_layout: bool = True,
        union: bool = False,
        refine: bool = False,
    ) -> TableFinder: ...
    def repair_flat_rbgs(self) -> None: ...
    @overload
    def get_images(
        self, full: Literal[False] = False
    ) -> list[tuple[int, int, int, int, int, str, str, str, str]]: ...
    @overload
    def get_images(
        self, full: Literal[True]
    ) -> list[tuple[int, int, int, int, int, str, str, str, str, int]]: ...
    @overload
    def get_image_bbox(
        self,
        name: str | tuple[int, int, int, int, int, str, str, str, str, int],
        transform: Literal[False, 0] = 0,
    ) -> Rect: ...
    @overload
    def get_image_bbox(
        self,
        name: str | tuple[int, int, int, int, int, str, str, str, str, int],
        transform: Literal[True, 1],
    ) -> tuple[Rect, Matrix]: ...
    def replace_image(
        self,
        xref: int,
        *,
        filename: str | None = None,
        pixmap: Pixmap | None = None,
        stream: bytes | None = None,
    ) -> None: ...
    def add_redact_annot(
        self,
        quad: Quad | RectLike,
        text: str | None = None,
        fontname: str | None = None,
        fontsize: float = 11,
        align: Literal[0, 1, 2] = 0,  # 0: left, 1: center, 2: right
        fill: tuple[float, ...] | None | Literal[False] = None,
        text_color: tuple[float, ...] | None = None,
        cross_out: bool = True,
    ) -> Annot: ...
    def clean_contents(self, sanitize: bool = True) -> None: ...
    def get_texttrace(self) -> list[dict[str, Any]]: ...
    @overload
    def get_drawings(
        self, extended: Literal[False] = False
    ) -> list[DrawingPathDict]: ...
    @overload
    def get_drawings(self, extended: Literal[True]) -> list[DrawingDict]: ...
    def insert_image(
        self,
        rect: Rect,
        *,
        alpha: int = -1,
        filename: str | None = None,
        height: int = 0,
        keep_proportion: bool = True,
        mask: bytes | bytearray | Any = None,  # io.BytesIO
        oc: int = 0,
        overlay: bool = True,
        pixmap: Pixmap | None = None,
        rotate: int = 0,
        stream: bytes | bytearray | Any = None,  # io.BytesIO
        width: int = 0,
        xref: int = 0,
    ) -> int: ...
    def apply_redactions(
        self,
        images: int = PDF_REDACT_IMAGE_PIXELS,
        graphics: int = PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
        text: int = PDF_REDACT_TEXT_REMOVE,
    ) -> bool: ...
    def draw_line(
        self,
        p1: PointLike,
        p2: PointLike,
        color: tuple[float, ...] | None = (0,),
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        morph: tuple[PointLike, Matrix] | None = None,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_zigzag(
        self,
        p1: PointLike,
        p2: PointLike,
        breadth: float = 2,
        color: tuple[float, ...] | None = (0,),
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        morph: tuple[PointLike, Matrix] | None = None,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_squiggle(
        self,
        p1: PointLike,
        p2: PointLike,
        breadth: float = 2,
        color: tuple[float, ...] | None = (0,),
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        morph: tuple[PointLike, Matrix] | None = None,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_circle(
        self,
        center: PointLike,
        radius: float,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        morph: tuple[PointLike, Matrix] | None = None,
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_oval(
        self,
        rect: RectLike | Quad,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        morph: tuple[PointLike, Matrix] | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_sector(
        self,
        center: PointLike,
        point: PointLike,
        beta: float,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        fullSector: bool = True,
        morph: tuple[PointLike, Matrix] | None = None,
        width: float = 1,
        closePath: bool = False,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_polyline(
        self,
        points: Sequence[PointLike],
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        width: float = 1,
        morph: tuple[PointLike, Matrix] | None = None,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        closePath: bool = False,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_bezier(
        self,
        p1: PointLike,
        p2: PointLike,
        p3: PointLike,
        p4: PointLike,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        width: float = 1,
        morph: tuple[PointLike, Matrix] | None = None,
        closePath: bool = False,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_curve(
        self,
        p1: PointLike,
        p2: PointLike,
        p3: PointLike,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        width: float = 1,
        morph: tuple[PointLike, Matrix] | None = None,
        closePath: bool = False,
        lineCap: int = 0,
        lineJoin: int = 0,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def draw_rect(
        self,
        rect: RectLike,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        morph: tuple[PointLike, Matrix] | None = None,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
        radius: float | tuple[float, float] | None = None,
    ) -> Point: ...
    def draw_quad(
        self,
        quad: Quad,
        color: tuple[float, ...] | None = (0,),
        fill: tuple[float, ...] | None = None,
        dashes: str | None = None,
        width: float = 1,
        lineCap: int = 0,
        lineJoin: int = 0,
        morph: tuple[PointLike, Matrix] | None = None,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> Point: ...
    def insert_text(
        self,
        point: PointLike,
        text: str | Sequence[str],
        *,
        fontsize: float = 11,
        lineheight: float | None = None,
        fontname: str = "helv",
        fontfile: str | None = None,
        set_simple: int = 0,
        encoding: int = 0,
        color: tuple[float, ...] | None = None,
        fill: tuple[float, ...] | None = None,
        border_width: float = 0.05,
        miter_limit: float = 1,
        render_mode: int = 0,
        rotate: int = 0,
        morph: tuple[PointLike, Matrix] | None = None,
        overlay: bool = True,
        stroke_opacity: float = 1,
        fill_opacity: float = 1,
        oc: int = 0,
    ) -> int: ...
    def insert_textbox(
        self,
        rect: RectLike,
        buffer: str | Sequence[str],
        *,
        align: int = 0,
        border_width: float = 0.05,
        color: tuple[float, ...] | None = None,
        encoding: int = 0,
        expandtabs: int = 1,
        fill_opacity: float = 1,
        fill: tuple[float, ...] | None = None,
        fontfile: str | None = None,
        fontname: str = "helv",
        fontsize: float = 11,
        lineheight: float | None = None,
        miter_limit: float = 1,
        morph: tuple[PointLike, Matrix] | None = None,
        oc: int = 0,
        overlay: bool = True,
        render_mode: int = 0,
        rotate: int = 0,
        set_simple: int = 0,
        stroke_opacity: float = 1,
    ) -> float: ...
    def show_pdf_page(
        self,
        rect: Rect | IRect | tuple[float, float, float, float] | list[float],
        docsrc: Document,
        pno: int = 0,
        keep_proportion: bool = True,
        overlay: bool = True,
        oc: int = 0,
        rotate: int = 0,
        clip: Rect
        | IRect
        | tuple[float, float, float, float]
        | list[float]
        | None = None,
    ) -> int: ...
    @property
    def rect(self) -> Rect: ...
    @property
    def mediabox(self) -> Rect: ...
    @property
    def mediabox_size(self) -> Point: ...
    @property
    def cropbox(self) -> Rect: ...
    @property
    def cropbox_position(self) -> Point: ...
    @property
    def bleedbox(self) -> Rect: ...
    @property
    def trimbox(self) -> Rect: ...
    def bound(self) -> Rect: ...
    @property
    def rotation_matrix(self) -> Matrix: ...
    @property
    def derotation_matrix(self) -> Matrix: ...
    @property
    def rotation(self) -> int: ...
    @property
    def number(self) -> int: ...
    @property
    def xref(self) -> int: ...
    @property
    def parent(self) -> Document: ...
