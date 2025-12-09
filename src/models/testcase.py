from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional, List


class TestPriority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TestStatus(str, Enum):
    NOT_TESTED = "Not Tested"
    PASSED = "Passed"
    FAILED = "Failed"
    BLOCKED = "Blocked"


class TestCase(BaseModel):
    id: str = Field(..., description="테스트 케이스 ID")
    title: str = Field(..., description="테스트 케이스 제목")
    description: str = Field(..., description="테스트 케이스 설명")
    preconditions: List[str] = Field(default_factory=list, description="사전 조건")
    test_steps: List[str] = Field(..., description="테스트 단계 (구체적인 동작 포함)")
    expected_result: str = Field(..., description="예상 결과")
    priority: TestPriority = Field(default=TestPriority.MEDIUM, description="우선순위")
    status: TestStatus = Field(default=TestStatus.NOT_TESTED, description="테스트 상태")
    requirement_ref: Optional[str] = Field(default=None, description="요구사항 참조")
    tags: List[str] = Field(default_factory=list, description="태그")
    screen_path: Optional[str] = Field(default=None, description="화면 경로/위치")
    ui_elements: List[str] = Field(default_factory=list, description="사용되는 UI 요소")
    test_data: Optional[str] = Field(default=None, description="테스트 데이터/입력값")
    validation_points: List[str] = Field(default_factory=list, description="검증 포인트")

