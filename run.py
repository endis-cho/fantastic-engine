"""
재생목록 테스트 케이스 생성 실행 스크립트
CMD에서 실행 가능한 간단한 버전
"""
import sys
import os
from pathlib import Path

# 현재 스크립트의 디렉토리를 프로젝트 루트로 설정
project_root = Path(__file__).parent
os.chdir(project_root)
sys.path.insert(0, str(project_root))

try:
    from src.parser.pdf import PDFParser
    from src.generator.engine import TestCaseGenerator
    from src.exporter.excel import ExcelExporter
    from src.models.requirement import Requirement
except ImportError as e:
    print(f"모듈 import 오류: {e}")
    print("\n의존성이 설치되지 않았을 수 있습니다. 다음 명령어를 실행하세요:")
    print("  pip install pydantic openpyxl pypdf")
    sys.exit(1)


def main():
    """메인 실행 함수"""
    기획서_경로 = r"C:\Users\Dreamus\Downloads\testcase 자동화_기획서"
    출력_파일 = "재생목록_테스트케이스.xlsx"

    print("=" * 80)
    print("재생목록 기능 테스트 케이스 자동 생성")
    print("=" * 80)
    print()

    # 경로 확인
    input_path = Path(기획서_경로)
    if not input_path.exists():
        print(f"오류: 기획서 디렉토리가 존재하지 않습니다: {기획서_경로}")
        return

    print("기획서 파싱 중...")
    requirements = []
    pdf_parser = PDFParser()

    for file_path in input_path.glob("*.pdf"):
        if "재생목록" not in file_path.name:
            continue

        try:
            print(f"  처리 중: {file_path.name}")
            reqs = pdf_parser.parse(str(file_path))

            재생목록_요구사항 = [
                req for req in reqs
                if "재생목록" in req.title or "재생목록" in req.description or "재생목록" in str(req.related_features)
            ]

            requirements.extend(재생목록_요구사항)
            print(f"    ✓ {len(재생목록_요구사항)}개 요구사항 추출")

        except Exception as e:
            print(f"    ✗ 오류: {e}")
            import traceback
            traceback.print_exc()

    if not requirements:
        print("\n경고: 재생목록 관련 요구사항이 없습니다.")
        return

    print(f"\n총 {len(requirements)}개의 재생목록 관련 요구사항을 찾았습니다.\n")

    # 테스트 케이스 생성
    print("테스트 케이스 생성 중...")
    generator = TestCaseGenerator()
    testcases = generator.generate(requirements)

    재생목록_테스트케이스 = [
        tc for tc in testcases
        if "재생목록" in tc.title or "재생목록" in tc.description or "재생목록" in str(tc.tags)
    ]
    testcases = 재생목록_테스트케이스

    print(f"생성된 테스트 케이스: {len(testcases)}개\n")

    # Excel 내보내기
    print("Excel 파일로 내보내는 중...")
    try:
        exporter = ExcelExporter()
        exporter.export(testcases, 출력_파일)
        print(f"완료! 출력 파일: {출력_파일}")
    except Exception as e:
        print(f"내보내기 오류: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n실행이 취소되었습니다.")
    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
        input("\n계속하려면 Enter를 누르세요...")

