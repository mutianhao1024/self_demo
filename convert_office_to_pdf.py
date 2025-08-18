import os
import win32com.client as win32
from PIL import Image
from pathlib import Path
import logging
import sys
from datetime import datetime

"""
word,excel转为ppt。
优点：排版 100% 还原、支持 VBA 宏、批注、页眉页脚等所有 Office 特性。
缺点：只能在 Windows 且已装 Office 的机器上跑。

使用方法：python convert_office_to_pdf.py MDM_user.xlsx  宠物视频行业合作企业.xlsx
"""
# -------------------- 日志配置 --------------------
LOG_FILE = Path(__file__).with_name("convert.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)  # 控制台也输出
    ]
)
logger = logging.getLogger("office2pdf")

# -------------------- 业务常量 --------------------
WORD_SUFFIXES = {".doc", ".docx", ".docm", ".dotx", ".dotm"}
EXCEL_SUFFIXES = {".xls", ".xlsx", ".xlsm", ".xlsb", ".xltx", ".xltm"}
IMG_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"}


# -------------------- 转换函数 --------------------
def convert(file_path: str, pdf_path: str = None) -> bool:
    """
    转换成功返回 True，失败返回 False
    """
    file_path = Path(file_path).resolve()
    if pdf_path is None:
        pdf_path = file_path.with_suffix(".pdf")
    else:
        pdf_path = Path(pdf_path)

    suffix = file_path.suffix.lower()

    try:
        if suffix in WORD_SUFFIXES:
            app = win32.Dispatch("Word.Application")
            app.Visible = False
            doc = app.Documents.Open(str(file_path))
            doc.ExportAsFixedFormat(
                OutputFileName=str(pdf_path),
                ExportFormat=17,  # wdExportFormatPDF
                OpenAfterExport=False,
                OptimizeFor=0,
                CreateBookmarks=1
            )
            doc.Close(False)
            app.Quit()

        elif suffix in EXCEL_SUFFIXES:
            app = win32.Dispatch("Excel.Application")
            app.Visible = False # 不弹窗
            wb = app.Workbooks.Open(str(file_path))
            ps = wb.ActiveSheet.PageSetup
            ps.Orientation = 2  # xlLandscape
            ps.FitToPagesWide = 1
            ps.FitToPagesTall = False
            ps.Zoom = False
            wb.ExportAsFixedFormat(0, str(pdf_path))  # xlTypePDF
            wb.Close(False)
            app.Quit()
        elif suffix in IMG_SUFFIXES:
            img = Image.open(file_path).convert("RGB")  # 统一 RGB
            img.save(pdf_path, "PDF", resolution=100.0)

        else:
            raise ValueError(f"不支持的文件格式：{suffix}")

        logger.info(f"成功: {file_path} -> {pdf_path}")
        return True

    except Exception as e:
        logger.error(f"失败: {file_path} -> 原因: {e}")
        return False


# -------------------- CLI --------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        logger.warning("用法: python convert_office_to_pdf.py <file1> [file2 ...]")
        sys.exit(0)

    for src in sys.argv[1:]:
        convert(src)
