# PJT

## 프로젝트 소개
FastAPI 백엔드 + Vue 3 프론트엔드 + SQLite를 사용하는 풀스택 프로젝트입니다.

## 폴더 구조
- `backend/`: FastAPI 서버
- `frontend/`: Vue 3 + Vite 앱
- `.env`: 환경 변수
- `requirements.txt`: Python 의존성

## 실행 방법
백엔드 디렉토리에서
uvicorn app.main:app --reload
새로운 터미널 열고 프론트 디렉토리에서
npm install
npm run dev

### 백엔드
```bash
cd backend

source .venv/Scripts/activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
