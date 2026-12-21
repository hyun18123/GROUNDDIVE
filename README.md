# GROUNDDIVE

Python 기반 Gemini AI 데스크톱 에이전트 프로젝트입니다. Windows 11을 우선 지원하며, 화면 인식·컴퓨터 제어·음성 대화를 단계적으로 구현합니다.

## 현재 구현

- PySide6 기반 다크 테마 데스크톱 UI
- Gemini 텍스트 대화 연결
- API 키를 환경변수로 관리
- 작업 상태 표시 및 대화 기록 화면
- 컴퓨터 제어는 아직 비활성화 상태이며, 안전 승인 구조를 추가한 뒤 구현합니다.

## 실행

1. Python 3.11 이상 설치
2. 가상환경 생성 및 패키지 설치

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. `.env.example`을 `.env`로 복사하고 `GEMINI_API_KEY` 입력
4. 실행

```powershell
python main.py
```

## 설정

- `GEMINI_API_KEY`: Google AI Studio에서 발급한 API 키
- `GEMINI_MODEL`: 사용할 Gemini 모델 ID (기본값: `gemini-2.5-flash`)

API 키가 없으면 앱 UI는 실행되지만 AI 요청은 안내 메시지를 표시합니다.

## 안전 원칙

컴퓨터 제어 기능은 현재 제공하지 않습니다. 향후 구현 시 허용된 동작만 실행하고, 민감한 작업은 사용자 확인을 요구하며, 언제든 중지할 수 있는 긴급 정지 기능을 포함합니다.

## 프로젝트 구조

```text
GROUNDDIVE/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   └── settings.py
├── ai/
│   └── gemini.py
└── interface/
    └── main_window.py
```
