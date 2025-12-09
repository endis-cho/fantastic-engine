from pydantic import BaseModel, Field
from typing import Optional, List, Dict


class Requirement(BaseModel):
    id: str = Field(..., description="요구사항 ID")
    title: str = Field(..., description="요구사항 제목")
    description: str = Field(..., description="요구사항 설명")
    acceptance_criteria: List[str] = Field(default_factory=list, description="수용 기준")
    priority: Optional[str] = Field(default=None, description="우선순위")
    related_features: List[str] = Field(default_factory=list, description="관련 기능")
    ui_elements: List[str] = Field(default_factory=list, description="UI 요소 (버튼, 메뉴 등)")
    screen_info: Optional[str] = Field(default=None, description="화면 정보/경로")
    detailed_steps: List[str] = Field(default_factory=list, description="상세 동작 단계")
    test_data: Dict[str, str] = Field(default_factory=dict, description="테스트 데이터")
    validation_points: List[str] = Field(default_factory=list, description="검증 포인트")
    metadata: Dict[str, str] = Field(default_factory=dict, description="추가 메타데이터")

