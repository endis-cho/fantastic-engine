"""
테스트 케이스 자동 생성 프로그램 메인 실행 스크립트
"""
import argparse
from pathlib import Path
from typing import List
from src.parser.base import DocumentParser
from src.generator.engine import TestCaseGenerator
from src.exporter.excel import ExcelExporter
from src.models.requirement import Requirement


def find_parser(file_path: str) -> DocumentParser:
    """파일 형식에 맞는 파서 찾기"""
    from src.parser.pdf import PDFParser

    parsers = [PDFParser()]

    for parser in parsers:
        if parser.supports(file_path):
            return parser

    raise ValueError(f"지원하지 않는 파일 형식: {file_path}")


def main():
    """메인 실행 함수"""
    parser = argparse.ArgumentParser(description="기획서 기반 테스트 케이스 자동 생성")
    parser.add_argument("input_dir", type=str, help="기획서가 있는 디렉토리 경로")
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="testcases.xlsx",
        help="출력 파일 경로 (기본: testcases.xlsx)",
    )
    parser.add_argument(
        "-f",
        "--format",
        type=str,
        choices=["excel", "json", "markdown"],
        default="excel",
        help="출력 형식 (기본: excel)",
    )

    args = parser.parse_args()

    input_path = Path(args.input_dir)
    if not input_path.exists():
        print(f"오류: 입력 디렉토리가 존재하지 않습니다: {args.input_dir}")
        return

    # 기획서 파싱 (재생목록 관련만)
    print("재생목록 기능 기획서 파싱 중...")
    requirements: List[Requirement] = []

    for file_path in input_path.glob("**/*"):
        if file_path.is_file():
            # 재생목록 관련 파일만 처리
            if "재생목록" not in file_path.name:
                continue

            try:
                doc_parser = find_parser(str(file_path))
                reqs = doc_parser.parse(str(file_path))
                
                # 재생목록 기능 관련 요구사항만 필터링
                재생목록_요구사항 = [
                    req for req in reqs
                    if "재생목록" in req.title or "재생목록" in req.description or "재생목록" in str(req.related_features)
                ]
                
                requirements.extend(재생목록_요구사항)
                print(f"  ✓ {file_path.name}: {len(재생목록_요구사항)}개 재생목록 요구사항 추출")
            except ValueError:
                # 지원하지 않는 파일 형식은 건너뜀
                pass
            except Exception as e:
                print(f"경고: {file_path.name} 파싱 실패: {e}")

    if not requirements:
        print("경고: 재생목록 관련 요구사항이 없습니다.")
        return

    print(f"\n총 {len(requirements)}개의 재생목록 관련 요구사항을 찾았습니다.\n")

    # 테스트 케이스 생성
    print("재생목록 테스트 케이스 생성 중...")
    generator = TestCaseGenerator()
    testcases = generator.generate(requirements)
    
    # 재생목록 관련 테스트 케이스만 필터링
    재생목록_테스트케이스 = [
        tc for tc in testcases
        if "재생목록" in tc.title or "재생목록" in tc.description or "재생목록" in str(tc.tags)
    ]
    testcases = 재생목록_테스트케이스

    print(f"생성된 테스트 케이스: {len(testcases)}개")

    # 내보내기
    print(f"{args.format} 형식으로 내보내는 중...")
    if args.format == "excel":
        exporter = ExcelExporter()
        exporter.export(testcases, args.output)
    else:
        print(f"경고: {args.format} 형식은 아직 구현되지 않았습니다.")

    print(f"완료! 출력 파일: {args.output}")


if __name__ == "__main__":
    main()

