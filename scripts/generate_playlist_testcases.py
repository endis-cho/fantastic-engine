"""
재생목록 기능 테스트 케이스 생성 스크립트
"""
import sys
from pathlib import Path

# 프로젝트 루트를 path에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.main import main
import argparse


def generate_playlist_testcases():
    """재생목록 기능 테스트 케이스 생성"""
    기획서_경로 = r"C:\Users\Dreamus\Downloads\testcase 자동화_기획서"
    출력_파일 = "재생목록_테스트케이스.xlsx"

    # argparse 설정을 시뮬레이션
    sys.argv = [
        "generate_playlist_testcases.py",
        기획서_경로,
        "-o",
        출력_파일,
        "-f",
        "excel",
    ]

    print("=" * 80)
    print("재생목록 기능 테스트 케이스 자동 생성")
    print("=" * 80)
    print()

    try:
        main()
    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    generate_playlist_testcases()

