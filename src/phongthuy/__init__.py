"""phongthuy — corpus luật phong thủy + quy chuẩn xây dựng VN kiểm tra được bằng máy."""

__version__ = "0.1.0"

from .engine import evaluate, load_corpus  # noqa: F401
from .huyenkhong import chart  # noqa: F401
from .menh import cung_menh  # noqa: F401
from .plan import load_plan  # noqa: F401
