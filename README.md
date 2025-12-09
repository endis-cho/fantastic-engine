# TestCase Generator

기획서 기반 테스트 케이스 자동 생성 도구

## 기능

- 기획서 문서 파싱 (PDF, Word, Excel 등)
- 요구사항 기반 테스트 케이스 자동 생성
- Excel/JSON/Markdown 형식으로 내보내기

## 설치

```bash
# UV 설치 (Python 패키지 관리 도구)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 가상 환경 생성 및 의존성 설치
uv venv
uv pip install -e .
```

## 사용 방법

```bash
# 기본 실행 (Excel 형식)
python src/main.py 기획서폴더경로

# 출력 파일 지정
python src/main.py 기획서폴더경로 -o output.xlsx

# 출력 형식 지정
python src/main.py 기획서폴더경로 -f excel
```

## 프로젝트 구조

```
.
├── src/
│   ├── models/          # 데이터 모델
│   ├── parser/          # 문서 파서
│   ├── generator/       # 테스트 케이스 생성 엔진
│   ├── exporter/        # 내보내기 모듈
│   └── main.py          # 메인 실행 스크립트
├── pyproject.toml       # 프로젝트 설정
└── README.md
```

## 개발 예정

- [ ] PDF 문서 파서 구현
- [ ] Word 문서 파서 구현
- [ ] Excel 문서 파서 구현
- [ ] JSON/Markdown 내보내기 구현
- [ ] CLI 인터페이스 개선

