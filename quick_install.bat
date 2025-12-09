@echo off
echo ========================================
echo 의존성 패키지 설치 중...
echo ========================================
echo.

cd /d "%~dp0"

echo Python 버전 확인:
python --version
echo.

echo pip 업그레이드 중...
python -m pip install --upgrade pip
echo.

echo 패키지 설치 중...
pip install -r requirements.txt
echo.

echo ========================================
echo 설치 완료!
echo ========================================
echo.
echo 이제 다음 명령어로 테스트 케이스를 생성할 수 있습니다:
echo   python generate_testcase_now.py
echo.

pause

