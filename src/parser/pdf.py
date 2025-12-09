"""
PDF 문서 파서

Steps:
1. PDF 파일 텍스트 추출
2. 구조 분석 (헤더, 섹션, 요구사항)
3. 요구사항 정보 추출
"""
import re
from pathlib import Path
from typing import List, Dict
from pypdf import PdfReader
from src.parser.base import DocumentParser
from src.models.requirement import Requirement


class PDFParser(DocumentParser):
    """PDF 문서 파서"""

    def supports(self, file_path: str) -> bool:
        """PDF 파일 지원 여부 확인"""
        return file_path.lower().endswith(".pdf")

    def parse(self, file_path: str) -> List[Requirement]:
        """PDF 문서를 파싱하여 요구사항 리스트 반환"""
        try:
            reader = PdfReader(file_path)
            full_text = ""

            # 모든 페이지에서 텍스트 추출
            for page in reader.pages:
                full_text += page.extract_text() + "\n"

            # 요구사항 추출
            requirements = self._extract_requirements(full_text, file_path)
            return requirements

        except Exception as e:
            print(f"PDF 파싱 오류 ({file_path}): {e}")
            return []

    def _extract_requirements(self, text: str, file_path: str) -> List[Requirement]:
        """
        텍스트에서 요구사항 추출
        
        Steps:
        1. 섹션/기능 단위로 분리
        2. 요구사항 ID, 제목, 설명 추출
        3. 수용 기준 추출
        """
        requirements = []
        file_name = Path(file_path).stem

        # FLO 앱 기획서 패턴 분석
        # 패턴 1: [UID-XX] 또는 [REQ-XX] 형식의 요구사항 ID
        # 패턴 2: 번호 목록 (1., 2., 3. 등)
        # 패턴 3: 기능/화면 단위로 분리

        # 섹션별로 분리 시도
        sections = self._split_into_sections(text)

        for idx, section in enumerate(sections, 1):
            if not section.strip():
                continue

            # 요구사항 ID 추출
            req_id_match = re.search(r"\[?(UID|REQ|PRDP)[-_]?(\d+)\]?", section, re.IGNORECASE)
            req_id = f"REQ-{idx:03d}"
            if req_id_match:
                req_id = f"{req_id_match.group(1).upper()}-{req_id_match.group(2)}"

            # 제목 추출 (첫 번째 줄 또는 특정 패턴)
            title = self._extract_title(section, file_name)

            # 설명 추출
            description = self._clean_text(section[:1000])

            # 수용 기준 추출
            acceptance_criteria = self._extract_acceptance_criteria(section)

            # 우선순위 추출
            priority = self._extract_priority(section)

            # 관련 기능 추출
            related_features = self._extract_features(section, file_name)

            # UI 요소 추출 (버튼, 메뉴 등)
            ui_elements = self._extract_ui_elements(section)

            # 화면 정보 추출
            screen_info = self._extract_screen_info(section)

            # 상세 동작 단계 추출
            detailed_steps = self._extract_detailed_steps(section)

            # 테스트 데이터 추출
            test_data = self._extract_test_data(section)

            # 검증 포인트 추출
            validation_points = self._extract_validation_points(section)

            # 재생목록 관련 요구사항만 필터링
            if not any(keyword in section.lower() or keyword in title.lower() or keyword in file_name.lower() 
                      for keyword in ["재생목록", "playlist", "플레이리스트"]):
                continue

            if title:
                requirement = Requirement(
                    id=req_id,
                    title=title,
                    description=description,
                    acceptance_criteria=acceptance_criteria,
                    priority=priority,
                    related_features=related_features,
                    ui_elements=ui_elements,
                    screen_info=screen_info,
                    detailed_steps=detailed_steps,
                    test_data=test_data,
                    validation_points=validation_points,
                    metadata={"source_file": Path(file_path).name},
                )
                requirements.append(requirement)

        return requirements

    def _split_into_sections(self, text: str) -> List[str]:
        """텍스트를 섹션별로 분리"""
        # 페이지 구분자 제거
        text = re.sub(r"\f", "\n", text)

        # 섹션 패턴 찾기
        # 1. 큰 제목 (대문자, 특수문자)
        # 2. 번호 목록
        # 3. 페이지 헤더/푸터 제거

        sections = []
        # 간단한 분리: 빈 줄 2개 이상으로 구분
        parts = re.split(r"\n\s*\n\s*\n", text)

        for part in parts:
            part = part.strip()
            if len(part) > 50:  # 최소 길이 체크
                sections.append(part)

        return sections

    def _extract_title(self, section: str, file_name: str) -> str:
        """섹션에서 제목 추출"""
        lines = section.split("\n")
        for line in lines[:5]:  # 처음 5줄만 확인
            line = line.strip()
            if line and len(line) < 100:
                # 제목 패턴: 짧고 명확한 문장
                if not re.match(r"^\d+[\.\)]", line):  # 번호로 시작하지 않는 경우
                    return line

        # 파일명에서 추출
        if "재생목록" in file_name:
            return file_name.replace("FLO_APP_UID_01_플레이어_재생목록_", "").replace(".pdf", "")

        return "요구사항"

    def _extract_acceptance_criteria(self, section: str) -> List[str]:
        """수용 기준 추출"""
        criteria = []

        # 패턴 1: "수용 기준:", "Acceptance Criteria:" 등의 키워드 이후
        criteria_patterns = [
            r"수용\s*기준[:\s]*(.+?)(?:\n\n|\n[A-Z])",
            r"Acceptance\s*Criteria[:\s]*(.+?)(?:\n\n|\n[A-Z])",
            r"AC[:\s]*(.+?)(?:\n\n|\n[A-Z])",
        ]

        for pattern in criteria_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE | re.DOTALL)
            for match in matches:
                criteria_text = match.group(1)
                # 번호 목록으로 분리
                items = re.split(r"\d+[\.\)]\s*", criteria_text)
                criteria.extend([item.strip() for item in items if item.strip()])

        # 패턴 2: 번호 목록 추출
        if not criteria:
            numbered_items = re.findall(r"\d+[\.\)]\s*([^\n]+)", section)
            criteria.extend([item.strip() for item in numbered_items[:10]])  # 최대 10개

        return criteria[:10]  # 최대 10개 반환

    def _extract_priority(self, section: str) -> str | None:
        """우선순위 추출"""
        priority_patterns = [
            r"우선순위[:\s]*([높음중낮음HighMediumLow]+)",
            r"Priority[:\s]*([HighMediumLow]+)",
            r"중요도[:\s]*([높음중낮음]+)",
        ]

        for pattern in priority_patterns:
            match = re.search(pattern, section, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    def _extract_features(self, section: str, file_name: str) -> List[str]:
        """관련 기능 추출 (메뉴 트리 구조)"""
        features = []

        # 파일명에서 메뉴 구조 추출
        # 파일명 패턴: FLO_APP_UID_01_플레이어_재생목록_공통 → 플레이어 > 재생목록 > 공통
        if "재생목록" in file_name:
            # 플레이어가 있으면 상위 메뉴로 추가
            if "플레이어" in file_name:
                features.append("플레이어")
            features.append("재생목록")

        if "공통" in file_name:
            features.append("공통")
        if "빠른선곡" in file_name:
            features.append("빠른선곡")
        if "설정" in file_name:
            features.append("설정")
        if "영상" in file_name:
            features.append("영상")
        if "음악" in file_name:
            features.append("음악")
        if "위젯" in file_name:
            features.append("위젯")

        # 텍스트에서 메뉴 계층 구조 추출
        menu_hierarchy_patterns = [
            r"홈\s*→\s*([^\n]+)",
            r"메인\s*→\s*([^\n]+)",
            r"플레이어\s*→\s*([^\n]+)",
        ]

        for pattern in menu_hierarchy_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                menu_items = match.group(1).strip().split("→")
                for item in menu_items:
                    item = item.strip()
                    if item and item not in features:
                        features.append(item)

        # 키워드 추출
        keywords = ["플레이어", "재생", "목록", "설정", "위젯", "홈"]
        for keyword in keywords:
            if keyword in section[:200]:
                if keyword not in features:
                    features.append(keyword)

        return features

    def _extract_ui_elements(self, section: str) -> List[str]:
        """UI 요소 추출 (버튼, 메뉴, 아이콘 등)"""
        ui_elements = []

        # 버튼 패턴
        button_patterns = [
            r"['\"](.+?버튼)['\"]",
            r"(.+?)\s*버튼",
            r"버튼[:\s]*([^\n]+)",
            r"(.+?)\s*클릭",
            r"(.+?)\s*선택",
        ]

        for pattern in button_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                element = match.group(1).strip()
                if element and len(element) < 50:
                    if element not in ui_elements:
                        ui_elements.append(element)

        # 메뉴 패턴
        menu_patterns = [
            r"메뉴[:\s]*([^\n]+)",
            r"(.+?)\s*메뉴",
        ]

        for pattern in menu_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                element = match.group(1).strip()
                if element and len(element) < 50:
                    if element not in ui_elements:
                        ui_elements.append(element)

        return ui_elements[:20]  # 최대 20개

    def _extract_screen_info(self, section: str) -> str | None:
        """화면 정보/경로 추출 (메뉴 트리 구조)"""
        screen_paths = []

        # 패턴 1: 명시적인 화면 경로
        screen_patterns = [
            r"화면[:\s]*([^\n]+)",
            r"페이지[:\s]*([^\n]+)",
            r"경로[:\s]*([^\n]+)",
        ]

        for pattern in screen_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                screen_info = match.group(1).strip()
                if len(screen_info) < 200:
                    screen_paths.append(screen_info)

        # 패턴 2: 화살표로 연결된 메뉴 경로
        arrow_patterns = [
            r"([^\n]+?)\s*→\s*([^\n]+)",
            r"([^\n]+?)\s*>\s*([^\n]+)",
            r"메인\s*→\s*([^\n]+)",
            r"홈\s*→\s*([^\n]+)",
        ]

        for pattern in arrow_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                if len(match.groups()) == 2:
                    path = f"{match.group(1).strip()} > {match.group(2).strip()}"
                else:
                    path = f"홈 > {match.group(1).strip()}"
                
                if path not in screen_paths:
                    screen_paths.append(path)

        # 패턴 3: 탭/섹션 구조 추출
        tab_patterns = [
            r"탭[:\s]*([^\n]+)",
            r"섹션[:\s]*([^\n]+)",
            r"메뉴[:\s]*([^\n]+)",
        ]

        for pattern in tab_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                menu = match.group(1).strip()
                if menu and len(menu) < 100:
                    screen_paths.append(menu)

        # 가장 구체적인 경로 반환
        if screen_paths:
            # 가장 긴 경로(구체적인 경로) 우선
            return max(screen_paths, key=len)

        return None

    def _extract_detailed_steps(self, section: str) -> List[str]:
        """상세 동작 단계 추출"""
        steps = []

        # 번호 목록으로 된 단계 추출
        step_patterns = [
            r"^\d+[\.\)]\s*([^\n]+)",
            r"^\d+[\.\)]\s*([^\n]+)",
        ]

        lines = section.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 번호 목록 패턴
            step_match = re.match(r"^\d+[\.\)]\s*(.+)", line)
            if step_match:
                step = step_match.group(1).strip()
                if step and len(step) > 10:  # 최소 길이
                    steps.append(step)

            # "다음과 같이", "순서대로" 등의 키워드 이후
            if any(keyword in line for keyword in ["다음과 같이", "순서대로", "단계별로"]):
                # 다음 몇 줄을 단계로 추출
                continue

        # 화살표나 화살표 패턴
        arrow_pattern = r"(.+?)\s*→\s*(.+)"
        arrow_matches = re.finditer(arrow_pattern, section)
        for match in arrow_matches:
            step = f"{match.group(1).strip()} → {match.group(2).strip()}"
            if step not in steps:
                steps.append(step)

        return steps[:15]  # 최대 15개

    def _extract_test_data(self, section: str) -> Dict[str, str]:
        """테스트 데이터 추출"""
        test_data = {}

        # 입력값 패턴
        input_patterns = [
            r"입력[:\s]*([^\n]+)",
            r"값[:\s]*([^\n]+)",
            r"데이터[:\s]*([^\n]+)",
        ]

        for pattern in input_patterns:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                value = match.group(1).strip()
                if value and len(value) < 100:
                    key = "입력값"
                    if key not in test_data:
                        test_data[key] = value

        return test_data

    def _extract_validation_points(self, section: str) -> List[str]:
        """검증 포인트 추출"""
        validation_points = []

        # 검증 관련 키워드
        validation_keywords = [
            r"확인[:\s]*([^\n]+)",
            r"검증[:\s]*([^\n]+)",
            r"표시[:\s]*([^\n]+)",
            r"표시되어야\s*함[:\s]*([^\n]+)",
            r"보여야\s*함[:\s]*([^\n]+)",
        ]

        for pattern in validation_keywords:
            matches = re.finditer(pattern, section, re.IGNORECASE)
            for match in matches:
                point = match.group(1).strip()
                if point and len(point) < 200:
                    if point not in validation_points:
                        validation_points.append(point)

        return validation_points[:10]  # 최대 10개

    def _clean_text(self, text: str) -> str:
        """텍스트 정리 (기획자 이름, 이슈 번호 제거 포함)"""
        # 여러 공백 제거
        text = re.sub(r"\s+", " ", text)
        
        # FQ 이슈 번호 제거 (FQ-10145, FQ-123 등)
        text = re.sub(r"FQ[-\s]*\d+", "", text, re.IGNORECASE)
        text = re.sub(r"\[FQ[-\s]*\d+\]", "", text, re.IGNORECASE)
        text = re.sub(r"\(FQ[-\s]*\d+\)", "", text, re.IGNORECASE)
        
        # 기획자 이름 및 개인정보 제거
        text = self._remove_author_names(text)
        
        # 특수 문자 정리
        text = text.strip()
        return text

    def _remove_author_names(self, text: str) -> str:
        """기획자 이름 및 개인정보 제거"""
        # 이메일 주소 제거
        text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "", text)
        
        # 기획자 관련 키워드 패턴
        author_patterns = [
            r"기획자[:\s]*([가-힣]{2,4})",
            r"작성자[:\s]*([가-힣]{2,4})",
            r"담당자[:\s]*([가-힣]{2,4})",
            r"PM[:\s]*([가-힣]{2,4})",
            r"Product Manager[:\s]*([가-힣]{2,4})",
            r"담당[:\s]*([가-힣]{2,4})",
            r"작성[:\s]*([가-힣]{2,4})",
            r"검토[:\s]*([가-힣]{2,4})",
            r"승인[:\s]*([가-힣]{2,4})",
            r"(\[기획자\][^\n]*)",
            r"(\[작성자\][^\n]*)",
            r"(\[담당자\][^\n]*)",
            r"(기획자\s*:\s*[^\n]*)",
            r"(작성자\s*:\s*[^\n]*)",
            r"(담당자\s*:\s*[^\n]*)",
        ]
        
        for pattern in author_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)
        
        # 전화번호 패턴 제거
        text = re.sub(r"\d{2,3}-\d{3,4}-\d{4}", "", text)
        text = re.sub(r"\d{3}-\d{4}-\d{4}", "", text)
        
        # 날짜 패턴에서 작성자 정보가 포함된 경우 제거
        date_author_patterns = [
            r"\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}\s*[가-힣]{2,4}",
            r"\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}\s*작성자[:\s]*[가-힣]{2,4}",
        ]
        
        for pattern in date_author_patterns:
            text = re.sub(pattern, "", text)
        
        # 연속된 공백 정리
        text = re.sub(r"\s+", " ", text)
        
        return text.strip()

