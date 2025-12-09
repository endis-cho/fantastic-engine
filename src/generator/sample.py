"""
샘플 테스트 케이스 생성
임의의 테스트 케이스를 생성합니다.
"""
from typing import List
from src.models.requirement import Requirement
from src.models.testcase import TestCase, TestPriority, TestStatus
from src.generator.engine import TestCaseGenerator


def create_sample_testcases() -> List[TestCase]:
    """재생목록 기능 관련 샘플 테스트 케이스 생성"""
    generator = TestCaseGenerator()
    
    # 재생목록 관련 샘플 요구사항
    sample_requirements = [
        Requirement(
            id="PRDP-166",
            title="재생목록 정리 기능",
            description="사용자가 재생목록을 정렬하고 정리할 수 있는 기능입니다.",
            acceptance_criteria=[
                "재생목록 목록에서 정리 버튼을 선택할 수 있어야 함",
                "정리 옵션(이름순, 날짜순, 아티스트순)을 선택할 수 있어야 함",
                "선택한 옵션에 따라 재생목록이 정렬되어 표시되어야 함",
                "정렬된 목록이 즉시 반영되어야 함",
            ],
            priority="high",
            related_features=["플레이어", "재생목록", "정리"],
            ui_elements=["정리 버튼", "이름순 정렬", "날짜순 정렬", "아티스트순 정렬"],
            screen_info="플레이어 > 재생목록 > 정리",
            detailed_steps=[
                "재생목록 화면 접근",
                "정리 버튼 클릭",
                "정렬 옵션 선택",
                "정렬 결과 확인",
            ],
            test_data={"정렬옵션": "이름순"},
            validation_points=[
                "정렬 옵션이 정상적으로 표시됨",
                "선택한 정렬 옵션이 적용됨",
                "재생목록이 정렬된 순서로 표시됨",
            ],
        ),
        Requirement(
            id="REQ-002",
            title="재생목록 빠른선곡 기능",
            description="재생목록에서 곡을 선택하여 즉시 재생하는 기능입니다.",
            acceptance_criteria=[
                "재생목록에서 곡을 선택하면 즉시 재생되어야 함",
                "재생 중인 곡이 재생목록에 표시되어야 함",
                "재생 상태가 정확하게 표시되어야 함",
            ],
            related_features=["플레이어", "재생목록", "빠른선곡"],
            ui_elements=["곡 선택", "재생 버튼"],
            screen_info="플레이어 > 재생목록",
            test_data={"선택곡": "첫 번째 곡"},
            validation_points=[
                "선택한 곡이 즉시 재생됨",
                "재생 중인 곡이 하이라이트됨",
            ],
        ),
        Requirement(
            id="REQ-003",
            title="재생목록 설정 기능",
            description="재생목록의 재생 설정을 변경할 수 있는 기능입니다.",
            acceptance_criteria=[
                "재생목록 설정 메뉴에 접근할 수 있어야 함",
                "반복 재생, 셔플 등 옵션을 변경할 수 있어야 함",
                "설정 변경 사항이 즉시 적용되어야 함",
            ],
            related_features=["플레이어", "재생목록", "설정"],
            ui_elements=["설정 버튼", "반복 재생 옵션", "셔플 옵션"],
            screen_info="플레이어 > 재생목록 > 설정",
            test_data={"반복재생": "전체 반복", "셔플": "켜기"},
            validation_points=[
                "설정 옵션이 정상적으로 표시됨",
                "설정 변경이 즉시 적용됨",
            ],
        ),
        Requirement(
            id="REQ-004",
            title="재생목록 공통 기능",
            description="재생목록의 공통 기능을 제공합니다.",
            acceptance_criteria=[
                "재생목록 목록이 정상적으로 표시되어야 함",
                "재생목록 정보가 정확하게 표시되어야 함",
                "재생목록 항목을 선택할 수 있어야 함",
            ],
            related_features=["플레이어", "재생목록", "공통"],
            ui_elements=["재생목록 목록", "재생목록 항목"],
            screen_info="플레이어 > 재생목록",
            validation_points=[
                "재생목록 목록이 표시됨",
                "재생목록 정보가 정확함",
            ],
        ),
    ]
    
    return generator.generate(sample_requirements)

