"""
테스트 케이스 템플릿 Excel 파일 구조 분석
"""
import sys
from pathlib import Path
from openpyxl import load_workbook

# 프로젝트 루트를 path에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def analyze_template(template_path: str):
    """템플릿 Excel 파일 구조 분석"""
    wb = load_workbook(template_path, data_only=True)

    print(f"템플릿 파일: {Path(template_path).name}\n")
    print(f"시트 목록: {wb.sheetnames}\n")

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"{'='*80}")
        print(f"시트: {sheet_name}")
        print(f"{'='*80}")

        # 행/열 정보
        print(f"최대 행: {ws.max_row}, 최대 열: {ws.max_column}\n")

        # 헤더 분석 (처음 5행)
        print("헤더 구조 (처음 5행):")
        for row_idx in range(1, min(6, ws.max_row + 1)):
            row_data = []
            for col_idx in range(1, min(21, ws.max_column + 1)):  # 최대 20열까지
                cell = ws.cell(row=row_idx, column=col_idx)
                value = cell.value
                if value is not None:
                    row_data.append(f"열{col_idx}: {value}")
            if row_data:
                print(f"  행 {row_idx}: {' | '.join(row_data)}")

        # 데이터 샘플 (헤더 다음 행부터 3개)
        print(f"\n데이터 샘플 (헤더 다음 3개 행):")
        header_end = 1
        for row_idx in range(header_end + 1, min(header_end + 4, ws.max_row + 1)):
            row_data = []
            for col_idx in range(1, min(21, ws.max_column + 1)):
                cell = ws.cell(row=row_idx, column=col_idx)
                value = cell.value
                if value is not None and str(value).strip():
                    row_data.append(f"열{col_idx}: {value}")
            if row_data:
                print(f"  행 {row_idx}: {' | '.join(row_data[:5])}")  # 처음 5개만

        # 병합된 셀 정보
        merged_cells = list(ws.merged_cells.ranges)
        if merged_cells:
            print(f"\n병합된 셀: {len(merged_cells)}개")
            for merged in merged_cells[:5]:  # 처음 5개만
                print(f"  {merged}")

        # 스타일 정보 (첫 번째 데이터 행)
        if ws.max_row > 1:
            print(f"\n스타일 정보 (헤더 행):")
            header_row = ws[1]
            for idx, cell in enumerate(header_row[:10], 1):  # 처음 10개 셀만
                if cell.value:
                    fill = cell.fill.patternType if cell.fill else "None"
                    font = cell.font.name if cell.font else "None"
                    alignment = cell.alignment.horizontal if cell.alignment else "None"
                    print(f"  열{idx} ({cell.value}): Fill={fill}, Font={font}, Align={alignment}")

        print()

    wb.close()


if __name__ == "__main__":
    template_path = r"C:\Users\Dreamus\Downloads\v8.7.0_신규기능_TC의 사본.xlsx"
    if len(sys.argv) > 1:
        template_path = sys.argv[1]

    analyze_template(template_path)

