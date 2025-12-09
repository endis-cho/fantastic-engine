"""
Excel 형식으로 테스트 케이스 내보내기
"""
from typing import List
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from src.models.testcase import TestCase


class ExcelExporter:
    """Excel 형식 테스트 케이스 내보내기"""

    def export(self, testcases: List[TestCase], output_path: str):
        """테스트 케이스를 Excel 파일로 내보내기"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Test Cases"

        # 헤더 설정 (기획서 내용 포함)
        headers = [
            "ID",
            "Title",
            "Description",
            "Preconditions",
            "Screen Path",
            "UI Elements",
            "Test Data",
            "Test Steps",
            "Expected Result",
            "Priority",
            "Status",
            "Requirement Ref",
            "Tags",
        ]
        ws.append(headers)

        # 헤더 스타일
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        # 데이터 추가
        for tc in testcases:
            row = [
                tc.id,
                tc.title,
                tc.description,
                "\n".join(tc.preconditions) if tc.preconditions else "",
                tc.screen_path or "",
                "\n".join(tc.ui_elements) if tc.ui_elements else "",
                tc.test_data or "",
                "\n".join(tc.test_steps) if tc.test_steps else "",
                tc.expected_result,
                tc.priority.value,
                tc.status.value,
                tc.requirement_ref or "",
                "\n".join(tc.tags) if tc.tags else "",
            ]
            ws.append(row)

        # 열 너비 자동 조정
        column_widths = {
            "A": 12,  # ID
            "B": 40,  # Title
            "C": 50,  # Description
            "D": 30,  # Preconditions
            "E": 25,  # Screen Path
            "F": 30,  # UI Elements
            "G": 25,  # Test Data
            "H": 60,  # Test Steps
            "I": 40,  # Expected Result
            "J": 12,  # Priority
            "K": 15,  # Status
            "L": 18,  # Requirement Ref
            "M": 30,  # Tags
        }

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # 셀 스타일 적용
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)

        # 저장
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        wb.save(output_path)

