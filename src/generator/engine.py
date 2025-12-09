"""
테스트 케이스 생성 엔진

기획서에서 추출한 요구사항을 기반으로 테스트 케이스를 자동 생성합니다.
"""
import re
from typing import List
from src.models.requirement import Requirement
from src.models.testcase import TestCase, TestPriority


class TestCaseGenerator:
    """테스트 케이스 생성 엔진"""

    def __init__(self):
        self.case_counter = 1

    def generate(self, requirements: List[Requirement]) -> List[TestCase]:
        """
        요구사항 리스트를 기반으로 테스트 케이스 생성
        
        Steps:
        1. 각 요구사항별로 테스트 케이스 생성
        2. 수용 기준(acceptance_criteria) 기반으로 테스트 시나리오 추출
        3. 정상 시나리오 및 경계값/예외 시나리오 생성
        """
        testcases = []

        for req in requirements:
            # 정상 플로우 테스트 케이스
            testcases.extend(self._generate_positive_cases(req))
            # 예외/경계값 테스트 케이스
            testcases.extend(self._generate_negative_cases(req))

        return testcases

    def _generate_positive_cases(self, requirement: Requirement) -> List[TestCase]:
        """정상 플로우 테스트 케이스 생성 (기획서 내용 상세 반영)"""
        cases = []

        if requirement.acceptance_criteria:
            for idx, criteria in enumerate(requirement.acceptance_criteria, 1):
                case_id = f"TC-{self.case_counter:04d}"
                self.case_counter += 1

                # 상세 테스트 단계 생성
                detailed_steps = self._create_detailed_steps(requirement, criteria)

                # 사전 조건 생성
                preconditions = self._create_preconditions(requirement)

                # 예상 결과 생성 (기획자 이름 제거)
                clean_criteria = self._clean_text(criteria)
                expected_result = self._create_expected_result(requirement, clean_criteria)

                # 검증할 기능명 추출
                feature_name = self._extract_feature_name_for_verification(requirement, criteria)
                
                # 메뉴 트리 기반 description 생성 (기획자 이름 제거)
                clean_criteria = self._clean_text(criteria)
                menu_tree_description = self._create_menu_tree_description(requirement, clean_criteria)
                
                testcase = TestCase(
                    id=case_id,
                    title=f"{feature_name} 검증",
                    description=menu_tree_description,
                    preconditions=preconditions,
                    test_steps=detailed_steps,
                    expected_result=expected_result,
                    priority=self._determine_priority(requirement),
                    requirement_ref=requirement.id,
                    tags=requirement.related_features.copy(),
                    screen_path=requirement.screen_info,
                    ui_elements=requirement.ui_elements.copy(),
                    test_data=self._format_test_data(requirement.test_data),
                    validation_points=requirement.validation_points.copy(),
                )
                cases.append(testcase)
        else:
            # 수용 기준이 없는 경우 상세 단계 활용
            case_id = f"TC-{self.case_counter:04d}"
            self.case_counter += 1

            # 기획서의 상세 단계가 있으면 사용
            if requirement.detailed_steps:
                test_steps = [f"{i+1}. {step}" for i, step in enumerate(requirement.detailed_steps)]
            else:
                test_steps = self._create_basic_steps(requirement)

            preconditions = self._create_preconditions(requirement)
            clean_desc = self._clean_text(requirement.description)
            expected_result = self._create_expected_result(requirement, clean_desc)

            # 검증할 기능명 추출
            feature_name = self._extract_feature_name(requirement)
            
            # 메뉴 트리 기반 description 생성 (기획자 이름 제거)
            clean_desc = self._clean_text(requirement.description)
            menu_tree_description = self._create_menu_tree_description(requirement, clean_desc)
            
            testcase = TestCase(
                id=case_id,
                title=f"{feature_name} 검증",
                description=menu_tree_description,
                preconditions=preconditions,
                test_steps=test_steps,
                expected_result=expected_result,
                priority=self._determine_priority(requirement),
                requirement_ref=requirement.id,
                tags=requirement.related_features.copy(),
                screen_path=requirement.screen_info,
                ui_elements=requirement.ui_elements.copy(),
                test_data=self._format_test_data(requirement.test_data),
                validation_points=requirement.validation_points.copy(),
            )
            cases.append(testcase)

        return cases

    def _generate_negative_cases(self, requirement: Requirement) -> List[TestCase]:
        """예외/경계값 테스트 케이스 생성"""
        cases = []

        # 공통 예외 케이스
        exception_scenarios = [
            ("잘못된 입력값 처리", "잘못된 입력값을 입력하고 오류 메시지 확인"),
            ("빈 값 처리", "필수 입력 필드를 비우고 오류 메시지 확인"),
            ("경계값 처리", "최소/최대 허용 값을 입력하고 동작 확인"),
        ]

        for scenario_title, scenario_desc in exception_scenarios:
            case_id = f"TC-{self.case_counter:04d}"
            self.case_counter += 1

            preconditions = self._create_preconditions(requirement)
            
            test_steps = []
            if requirement.screen_info:
                test_steps.append(f"1. {requirement.screen_info} 화면으로 이동")
            else:
                test_steps.append(f"1. {requirement.title} 기능 접근")
            
            test_steps.append(f"2. {scenario_desc}")
            test_steps.append("3. 시스템 반응 확인")

            # 검증할 기능명 추출
            feature_name = self._extract_feature_name(requirement)
            
            testcase = TestCase(
                id=case_id,
                title=f"{feature_name} {scenario_title} 검증",
                description=f"예외 시나리오: {scenario_desc}",
                preconditions=preconditions,
                test_steps=test_steps,
                expected_result="적절한 오류 메시지 표시 또는 예외 처리",
                priority=TestPriority.MEDIUM,
                requirement_ref=requirement.id,
                tags=requirement.related_features + ["예외처리"],
                screen_path=requirement.screen_info,
                ui_elements=requirement.ui_elements.copy(),
                validation_points=["오류 메시지 표시 확인"],
            )
            cases.append(testcase)

        return cases

    def _create_detailed_steps(self, requirement: Requirement, criteria: str) -> List[str]:
        """체크할 항목을 step별로 기술하는 테스트 단계 생성"""
        steps = []

        # 수용 기준을 체크 항목으로 변환
        if criteria:
            # 수용 기준에서 체크할 항목 추출
            criteria_cleaned = self._clean_text(criteria)
            criteria_cleaned = self._remove_unnecessary_text(criteria_cleaned)
            
            # 문장 단위로 분리
            sentences = re.split(r"[\.。]\s*", criteria_cleaned)
            
            step_num = 1
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence or len(sentence) < 3:
                    continue
                
                # 불필요한 문구 제거
                sentence = self._remove_unnecessary_text(sentence)
                
                if sentence:
                    # 체크 항목 형식으로 변환
                    check_item = self._format_as_check_item(sentence)
                    if check_item:
                        steps.append(f"{step_num}. {check_item}")
                        step_num += 1
                
                if step_num > 10:  # 최대 10개
                    break

        # 수용 기준이 없으면 검증 포인트를 체크 항목으로 사용
        if not steps and requirement.validation_points:
            for idx, point in enumerate(requirement.validation_points[:10], 1):
                cleaned_point = self._remove_unnecessary_text(point)
                if cleaned_point:
                    check_item = self._format_as_check_item(cleaned_point)
                    if check_item:
                        steps.append(f"{idx}. {check_item}")

        # 체크 항목이 없으면 기본 항목
        if not steps:
            steps.append("1. 기능 동작 확인")
            steps.append("2. 결과 표시 확인")

        return steps

    def _remove_unnecessary_text(self, text: str) -> str:
        """불필요한 문구 제거 (적용 문구, 기획자 이름, 페이지 네임, 이슈 번호 등)"""
        # 기획자 이름 제거 (이미 _clean_text에서 처리되지만 추가 확인)
        text = self._clean_text(text)
        
        # FQ 이슈 번호 제거 (FQ-10145, FQ-123 등)
        text = re.sub(r"FQ[-\s]*\d+", "", text, re.IGNORECASE)
        text = re.sub(r"\[FQ[-\s]*\d+\]", "", text, re.IGNORECASE)
        text = re.sub(r"\(FQ[-\s]*\d+\)", "", text, re.IGNORECASE)
        
        # 페이지 네임/번호 제거
        text = re.sub(r"페이지\s*\d+", "", text)
        text = re.sub(r"Page\s*\d+", "", text, re.IGNORECASE)
        text = re.sub(r"p\.\s*\d+", "", text, re.IGNORECASE)
        text = re.sub(r"p\s*\d+", "", text, re.IGNORECASE)
        
        # 적용 문구 제거
        apply_patterns = [
            r"적용\s*[:\s]*[^\n]*",
            r"적용\s*됨",
            r"적용\s*되어야\s*함",
            r"적용\s*되어야\s*합니다",
            r"적용\s*되어야\s*한다",
        ]
        for pattern in apply_patterns:
            text = re.sub(pattern, "", text, re.IGNORECASE)
        
        # 참조 문구 제거
        ref_patterns = [
            r"참조\s*[:\s]*[^\n]*",
            r"참고\s*[:\s]*[^\n]*",
            r"참조\s*사항",
        ]
        for pattern in ref_patterns:
            text = re.sub(pattern, "", text, re.IGNORECASE)
        
        # 날짜/버전 정보 제거
        text = re.sub(r"\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}", "", text)
        text = re.sub(r"v\d+\.\d+", "", text, re.IGNORECASE)
        text = re.sub(r"version\s*\d+", "", text, re.IGNORECASE)
        
        # 연속된 공백 정리
        text = re.sub(r"\s+", " ", text)
        
        return text.strip()

    def _format_as_check_item(self, text: str) -> str:
        """텍스트를 체크 항목 형식으로 변환"""
        if not text:
            return ""
        
        # 이미 체크 항목 형식인 경우
        if any(keyword in text for keyword in ["확인", "체크", "검증", "점검"]):
            return text
        
        # 동작 + 확인 형식으로 변환
        action_keywords = ["선택", "클릭", "입력", "이동", "수정", "삭제", "추가", "변경"]
        if any(keyword in text for keyword in action_keywords):
            # "~ 확인" 형식으로 변환
            if "확인" not in text:
                return f"{text} 확인"
        
        # 기본적으로 "~ 확인" 형식
        if "확인" not in text:
            return f"{text} 확인"
        
        return text

    def _create_basic_steps(self, requirement: Requirement) -> List[str]:
        """기본 테스트 단계 생성"""
        steps = []

        if requirement.screen_info:
            steps.append(f"1. {requirement.screen_info} 화면으로 이동")
        else:
            steps.append(f"1. {requirement.title} 화면 접근")

        if requirement.ui_elements:
            steps.append(f"2. '{requirement.ui_elements[0]}' 클릭")
        else:
            steps.append("2. 해당 기능 실행")

        if requirement.validation_points:
            steps.append(f"3. {requirement.validation_points[0]} 확인")
        else:
            steps.append("3. 결과 확인")

        return steps

    def _create_preconditions(self, requirement: Requirement) -> List[str]:
        """사전 조건 생성 (테스트 진행에 필요한 환경/내용만)"""
        preconditions = []
        
        # 기능별 필수 사전조건만 추가
        if "재생목록" in requirement.title or "재생목록" in str(requirement.related_features):
            preconditions.append("재생목록이 생성되어 있어야 함")
            preconditions.append("재생목록에 콘텐츠가 포함되어 있어야 함")
        
        # 특정 기능이 필요한 경우
        if any(keyword in requirement.title for keyword in ["빠른선곡", "빠른 선곡"]):
            preconditions.append("재생목록에 재생 가능한 콘텐츠가 있어야 함")
        
        if "설정" in requirement.title or "설정" in str(requirement.related_features):
            preconditions.append("재생목록 설정 화면에 접근 가능해야 함")
        
        # 화면 경로 기반 사전조건 (필요한 경우만)
        if requirement.screen_info:
            # 복잡한 경로인 경우에만 추가
            parts = [p.strip() for p in requirement.screen_info.split(">")]
            if len(parts) >= 3:
                # 깊은 메뉴 구조인 경우
                preconditions.append(f"{parts[0]} > {parts[1]} 메뉴 접근 가능해야 함")

        return preconditions

    def _create_expected_result(self, requirement: Requirement, criteria: str) -> str:
        """예상 결과 생성"""
        if requirement.validation_points:
            # 검증 포인트에서도 기획자 이름 제거
            clean_points = [self._clean_text(point) for point in requirement.validation_points[:3]]
            return "\n".join([p for p in clean_points if p])

        if criteria:
            # 수용 기준을 예상 결과로 변환 (이미 clean_text 적용됨)
            return criteria

        clean_title = self._clean_text(requirement.title)
        return f"{clean_title} 기능이 요구사항에 명시된 대로 정상 동작"

    def _format_test_data(self, test_data: dict) -> str | None:
        """테스트 데이터 포맷팅"""
        if not test_data:
            return None

        formatted = []
        for key, value in test_data.items():
            formatted.append(f"{key}: {value}")

        return " | ".join(formatted)

    def _extract_steps_from_criteria(self, criteria: str) -> List[str]:
        """수용 기준에서 테스트 단계 추출 (레거시)"""
        steps = []
        sentences = criteria.split(". ")

        for idx, sentence in enumerate(sentences, 1):
            if sentence.strip():
                steps.append(f"{idx}. {sentence.strip()}")

        return steps if steps else ["1. 해당 기능 실행", "2. 결과 확인"]

    def _determine_priority(self, requirement: Requirement) -> TestPriority:
        """요구사항 우선순위를 기반으로 테스트 케이스 우선순위 결정"""
        if not requirement.priority:
            return TestPriority.MEDIUM

        priority_map = {
            "high": TestPriority.HIGH,
            "high": TestPriority.HIGH,
            "중요": TestPriority.HIGH,
            "medium": TestPriority.MEDIUM,
            "중": TestPriority.MEDIUM,
            "low": TestPriority.LOW,
            "낮음": TestPriority.LOW,
        }

        return priority_map.get(requirement.priority.lower(), TestPriority.MEDIUM)

    def _extract_feature_name_for_verification(self, requirement: Requirement, criteria: str) -> str:
        """수용 기준에서 검증할 기능명 추출"""
        # 수용 기준에서 핵심 기능 키워드 추출
        feature_keywords = []
        
        # 버튼/메뉴명 추출
        if requirement.ui_elements:
            feature_keywords.extend(requirement.ui_elements[:2])
        
        # 수용 기준에서 동작 추출
        action_words = ["선택", "클릭", "입력", "정렬", "삭제", "추가", "수정", "조회", "재생"]
        for word in action_words:
            if word in criteria:
                # 동작 앞의 대상 찾기
                parts = criteria.split(word)
                if parts[0]:
                    feature_keywords.append(f"{parts[0].strip()}{word}")
        
        # 관련 기능에서 추출
        if requirement.related_features:
            feature_keywords.extend(requirement.related_features[:2])
        
        # 조합하여 기능명 생성
        if feature_keywords:
            # 가장 관련성 높은 키워드 선택
            feature_name = feature_keywords[0]
            # 너무 길면 줄임
            if len(feature_name) > 30:
                feature_name = feature_name[:30]
            return feature_name
        
        # 기본: 요구사항 제목에서 기능명 추출
        return self._extract_feature_name(requirement)

    def _extract_feature_name(self, requirement: Requirement) -> str:
        """요구사항에서 검증할 기능명 추출"""
        # 요구사항 제목에서 핵심 기능 추출
        title = requirement.title
        
        # "기능", "기획" 등 불필요한 단어 제거
        title = title.replace("기능", "").replace("기획", "").strip()
        
        # 관련 기능이 있으면 활용
        if requirement.related_features:
            features = " ".join(requirement.related_features[:2])
            if features:
                title = f"{features} {title}".strip()
        
        # UI 요소가 있으면 추가
        if requirement.ui_elements:
            ui = requirement.ui_elements[0]
            if ui not in title:
                title = f"{title} {ui}".strip()
        
        # 길이 제한
        if len(title) > 40:
            title = title[:40]
        
        return title if title else "기능"

    def _clean_text(self, text: str) -> str:
        """텍스트 정리 (기획자 이름 제거)"""
        import re
        
        # 기획자 이름 패턴 제거
        author_patterns = [
            r"기획자[:\s]*([가-힣]{2,4})",
            r"작성자[:\s]*([가-힣]{2,4})",
            r"담당자[:\s]*([가-힣]{2,4})",
            r"(\[기획자\][^\n]*)",
            r"(\[작성자\][^\n]*)",
            r"(\[담당자\][^\n]*)",
            r"(기획자\s*:\s*[^\n]*)",
            r"(작성자\s*:\s*[^\n]*)",
            r"(담당자\s*:\s*[^\n]*)",
        ]
        
        for pattern in author_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)
        
        # 이메일 제거
        text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "", text)
        
        # 연속된 공백 정리
        text = re.sub(r"\s+", " ", text)
        
        return text.strip()

    def _create_menu_tree_description(self, requirement: Requirement, detail: str) -> str:
        """메뉴 트리 구조에 맞게 description 생성"""
        description_parts = []

        # 1. 메뉴 경로/화면 경로
        if requirement.screen_info:
            description_parts.append(f"【화면 경로】\n{requirement.screen_info}")
        elif requirement.related_features:
            # 관련 기능을 메뉴 경로로 구성
            menu_path = " > ".join(requirement.related_features)
            description_parts.append(f"【화면 경로】\n{menu_path}")

        # 2. 기능 개요
        if requirement.title:
            description_parts.append(f"\n【기능 개요】\n{requirement.title}")

        # 3. 상세 설명 (기획자 이름 제거)
        if requirement.description:
            clean_desc = self._clean_text(requirement.description)
            if clean_desc:
                description_parts.append(f"\n【상세 설명】\n{clean_desc}")
        elif detail:
            clean_detail = self._clean_text(detail)
            if clean_detail:
                description_parts.append(f"\n【상세 설명】\n{clean_detail}")

        # 4. UI 요소
        if requirement.ui_elements:
            ui_list = ", ".join(requirement.ui_elements)
            description_parts.append(f"\n【주요 UI 요소】\n{ui_list}")

        # 5. 검증 대상 (기획자 이름 제거)
        if detail and "수용 기준" not in detail:
            clean_detail = self._clean_text(detail)
            if clean_detail:
                description_parts.append(f"\n【검증 대상】\n{clean_detail}")

        # 6. 관련 기능/태그
        if requirement.related_features:
            features = ", ".join(requirement.related_features)
            description_parts.append(f"\n【관련 기능】\n{features}")

        result = "\n".join(description_parts) if description_parts else self._clean_text(requirement.description)
        return result

