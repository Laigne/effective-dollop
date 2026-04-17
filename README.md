# Online Judge Test Version (FastAPI)

FastAPI + SQLite + async judge worker 기반의 최소 온라인 저지 테스트 프로젝트입니다.

## 0) 환경 설정(실패 원인 우선 해결)

이전 실패의 핵심 원인은 의존성 설치 전에 환경을 확인하지 않았던 점입니다. 먼저 아래 순서로 진행하세요.

```bash
python --version              # 3.11+ 권장
python scripts/check_env.py   # 현재 환경 진단
make setup                    # 가상환경 생성 + 의존성 설치
```

- `scripts/check_env.py`는 Python 버전/필수 바이너리/필수 모듈 설치 상태를 점검합니다.
- 네트워크 제한 환경에서는 `make setup`이 실패할 수 있으니, 사내 패키지 미러 또는 오프라인 wheel 캐시를 사용하세요.

## 1) 실행

```bash
make run
```

## 2) 테스트

```bash
make test
```

## 3) 빠른 점검

```bash
make env-check
make lint
```

## 주요 API

- `GET /health`
- `POST /problems`
- `GET /problems`
- `POST /submissions`
- `GET /submissions/{id}`
