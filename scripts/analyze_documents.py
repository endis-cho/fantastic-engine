"""
기획서 문서 분석 스크립트

PDF 파일들의 구조를 분석하고 요구사항을 추출합니다.
"""
import sys
from pathlib import Path

# 프로젝트 루트를 path에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.parser.pdf import PDFParser


def analyze_directory(directory_path: str):
    """디렉토리 내 모든 PDF 파일 분석"""
    pdf_parser = PDFParser()
    directory = Path(directory_path)

    if not directory.exists():
        print(f"오류: 디렉토리가 존재하지 않습니다: {directory_path}")
        return

    pdf_files = list(directory.glob("*.pdf"))
    if not pdf_files:
        print(f"경고: PDF 파일을 찾을 수 없습니다: {directory_path}")
        return

    print(f"발견된 PDF 파일: {len(pdf_files)}개\n")

    all_requirements = []

    for pdf_file in pdf_files:
        print(f"\n{'='*80}")
        print(f"파일: {pdf_file.name}")
        print(f"{'='*80}")

        try:
            requirements = pdf_parser.parse(str(pdf_file))
            print(f"추출된 요구사항: {len(requirements)}개\n")

            for req in requirements:
                print(f"  [{req.id}] {req.title}")
                print(f"      설명: {req.description[:100]}...")
                print(f"      수용 기준: {len(req.acceptance_criteria)}개")
                print(f"      관련 기능: {', '.join(req.related_features)}")
                print()

            all_requirements.extend(requirements)

        except Exception as e:
            print(f"오류: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{'='*80}")
    print(f"총 요구사항: {len(all_requirements)}개")
    print(f"{'='*80}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        default_path = r"C:\Users\Dreamus\Downloads\testcase 자동화_기획서"
        print(f"기본 경로 사용: {default_path}")
        analyze_directory(default_path)
    else:
        analyze_directory(sys.argv[1])

