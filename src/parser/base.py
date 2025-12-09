from abc import ABC, abstractmethod
from typing import List
from src.models.requirement import Requirement


class DocumentParser(ABC):
    """문서 파서 기본 클래스"""

    @abstractmethod
    def parse(self, file_path: str) -> List[Requirement]:
        """문서를 파싱하여 요구사항 리스트 반환"""
        pass

    @abstractmethod
    def supports(self, file_path: str) -> bool:
        """해당 파일 형식 지원 여부 확인"""
        pass

