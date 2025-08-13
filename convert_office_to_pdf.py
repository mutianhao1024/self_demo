import os
import win32com.client as win32
from pathlib import Path

"""
word,excel转为ppt。
优点：排版 100% 还原、支持 VBA 宏、批注、页眉页脚等所有 Office 特性。
缺点：只能在 Windows 且已装 Office 的机器上跑。

使用方法：python convert_office_to_pdf.py MDM_user.xlsx  宠物视频行业合作企业.xlsx
"""
# 支持的后缀
WORD_SUFFIXES = {".doc", ".docx", ".docm", ".dotx", ".dotm"}
EXCEL_SUFFIXES = {".xls", ".xlsx", ".xlsm", ".xlsb", ".xltx", ".xltm"}


def convert(file_path: str, pdf_path: str = None):
    file_path = Path(file_path).resolve()
    if pdf_path is None:
        pdf_path = file_path.with_suffix(".pdf")

    suffix = file_path.suffix.lower()

    if suffix in WORD_SUFFIXES:
        app = win32.Dispatch("Word.Application")
        doc = app.Documents.Open(str(file_path))
        doc.ExportAsFixedFormat(OutputFileName=str(pdf_path),
                                ExportFormat=17,  # wdExportFormatPDF
                                OpenAfterExport=False,
                                OptimizeFor=0,
                                CreateBookmarks=1)
        doc.Close(False)
        app.Quit()

    elif suffix in EXCEL_SUFFIXES:
        app = win32.Dispatch("Excel.Application")
        app.Visible = False  # 不弹窗
        wb = app.Workbooks.Open(str(file_path))
        ws = wb.ActiveSheet  # 也可 wb.Worksheets('Sheet1') 指定
        page = ws.PageSetup
        # 1. 纸张方向
        page.Orientation = 2  # 2 = xlLandscape (横向)
        # 2. 将所有列缩放成 1 页宽，行高不限
        page.FitToPagesWide = 1
        page.FitToPagesTall = False  # False 表示不限制高度
        # 3. 让缩放生效（必须同时把 Zoom 设成 False）
        page.Zoom = False
        # 可选：页边距
        # page.LeftMargin = page.RightMargin = app.InchesToPoints(0.2)

        wb.ExportAsFixedFormat(0, str(pdf_path))  # 0 = xlTypePDF

        wb.Close(False)
        app.Quit()
    else:
        raise ValueError("不支持的文件格式")


if __name__ == "__main__":
    import sys

    for src in sys.argv[1:]:
        convert(src)
        print(f"✅ {src} → {Path(src).with_suffix('.pdf')}")
