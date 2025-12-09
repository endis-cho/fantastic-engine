"""
재생목록 테스트 케이스 즉시 생성 및 Excel 파일 출력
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
    from src.generator.sample import create_sample_testcases
    from src.exporter.excel import ExcelExporter
    from src.models.requirement import Requirement
    from src.models.testcase import TestCase
except ImportError as e:
    print(f"모듈 import 오류: {e}")
    print("\n의존성이 설치되지 않았을 수 있습니다.")
    print("다음 명령어를 실행하세요: pip install -r requirements.txt")
    sys.exit(1)




def main():
    """메인 실행 함수"""
    기획서_경로 = r"C:\Users\Dreamus\Downloads\testcase 자동화_기획서"
    출력_파일 = "재생목록_테스트케이스.xlsx"

    print("=" * 80)
    print("재생목록 기능 테스트 케이스 생성")
    print("=" * 80)
    print()

    requirements = []
    pdf_parser = PDFParser()

    # PDF 파일에서 요구사항 추출 시도
    input_path = Path(기획서_경로)
    if input_path.exists():
        print("기획서 PDF 파일 파싱 중...")
        pdf_files = list(input_path.glob("*.pdf"))
        재생목록_파일 = [f for f in pdf_files if "재생목록" in f.name]
        
        if 재생목록_파일:
            print(f"발견된 재생목록 관련 PDF 파일: {len(재생목록_파일)}개\n")
            
            for file_path in 재생목록_파일:
                try:
                    print(f"  처리 중: {file_path.name}")
                    reqs = pdf_parser.parse(str(file_path))
                    
                    재생목록_요구사항 = [
                        req for req in reqs
                        if "재생목록" in req.title or "재생목록" in req.description or "재생목록" in str(req.related_features)
                    ]
                    
                    if not 재생목록_요구사항:
                        # 필터링 결과가 없으면 전체 요구사항 사용
                        재생목록_요구사항 = reqs
                    
                    requirements.extend(재생목록_요구사항)
                    print(f"    ✓ {len(재생목록_요구사항)}개 요구사항 추출")
                    
                except Exception as e:
                    print(f"    ✗ 파싱 오류: {e}")
        else:
            print(f"재생목록 관련 PDF 파일을 찾을 수 없습니다.\n")
    else:
        print(f"기획서 디렉토리를 찾을 수 없습니다: {기획서_경로}\n")

    # 요구사항이 없으면 샘플 테스트 케이스 생성
    use_sample = False
    if not requirements:
        print("경고: 재생목록 관련 요구사항이 없습니다.")
        print("샘플 테스트 케이스를 생성합니다...")
        use_sample = True

    # 테스트 케이스 생성
    if use_sample:
        print("샘플 테스트 케이스 생성 중...")
        testcases = create_sample_testcases()
    else:
        print(f"\n총 {len(requirements)}개의 재생목록 관련 요구사항을 찾았습니다.\n")
        print("테스트 케이스 생성 중...")
        generator = TestCaseGenerator()
        testcases = generator.generate(requirements)
        
        # 재생목록 관련 테스트 케이스만 필터링
        재생목록_테스트케이스 = [
            tc for tc in testcases
            if "재생목록" in tc.title or "재생목록" in tc.description or "재생목록" in str(tc.tags)
        ]
        
        if 재생목록_테스트케이스:
            testcases = 재생목록_테스트케이스
        else:
            # 필터링 결과가 없으면 전체 테스트 케이스 사용
            print("  (재생목록 필터링 결과가 없어 전체 테스트 케이스를 사용합니다)")

    print(f"생성된 테스트 케이스: {len(testcases)}개\n")

    # Excel 내보내기
    print("Excel 파일로 내보내는 중...")
    try:
        exporter = ExcelExporter()
        output_path = Path(출력_파일)
        exporter.export(testcases, str(output_path))
        
        full_path = output_path.absolute()
        print(f"✓ 완료!")
        print(f"\n출력 파일: {full_path}")
        print(f"\n생성된 테스트 케이스 미리보기:")
        print("-" * 80)
        
        for i, tc in enumerate(testcases[:5], 1):  # 처음 5개만 미리보기
            print(f"\n[{i}] {tc.id}: {tc.title}")
            print(f"    우선순위: {tc.priority.value} | 상태: {tc.status.value}")
            print(f"    요구사항 참조: {tc.requirement_ref}")
        
        if len(testcases) > 5:
            print(f"\n... 외 {len(testcases) - 5}개 더 (Excel 파일에서 전체 확인 가능)")
        
        print("\n" + "=" * 80)
        print("Excel 파일을 열어서 전체 테스트 케이스를 확인하세요!")
        print("=" * 80)
        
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

