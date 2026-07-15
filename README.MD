# Busan Full Course

FastAPI 백엔드, Vue 3 프론트엔드, SQLite를 사용하는 부산 관광 일정 서비스입니다.

## 주요 기능

- 부산 관광 장소 검색
- 카테고리·지역·위도·경도 범위 필터
- 관광 장소 상세 조회
- `sessionStorage` 기반 임시 여행 계획 관리
- 익명 게시판 CRUD

## 기술 스택

- Backend: Python, FastAPI, SQLite, SQLAlchemy, Uvicorn
- Frontend: Vue 3, Vite, JavaScript

## 폴더 구조

```text
PJT/
├─ backend/
│  ├─ app/
│  ├─ data/
│  │  └─ busan_tourism.db
│  ├─ posts/
│  ├─ tests/
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  └─ package.json
└─ README.md
```

## 실행 방법

### 백엔드

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

- 백엔드: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```

- 프론트엔드: `http://localhost:5173`

## 환경 변수(.env) 설정

- 백엔드 (`backend/.env`)
	- `KAKAO_MOBILITY_REST_API_KEY`: 카카오 모빌리티 REST API 키 (지도/검색 관련)
	- `OPENAI_API_KEY`: OpenAI API 키 (채팅/AI 기능)
	- `OPENAI_MODEL`: 사용 모델 이름 (예: gpt-5-mini)

- 프론트엔드 (`frontend/.env`)
	- `VITE_KAKAO_KEY`: 카카오 JavaScript SDK 앱키
	- `VITE_API_BASE_URL`: 백엔드 오리진 (개발시 `http://localhost:8000`)

설명: 개발 환경에서 `VITE_API_BASE_URL`이 잘못 설정되면 API 요청이 프론트엔드로 들어가 `index.html`(HTML)이 응답되어 JSON 파싱 오류가 발생합니다. 로컬 테스트에서는 백엔드 주소로 설정하거나 Vite proxy(`/api` → `http://localhost:8000`)를 사용하세요.

## 배포 (작성용 템플릿)

아래는 배포 시에 문서로 남겨둘 수 있는 템플릿입니다. 실제 서비스에 맞춰 값을 채워주세요.

- 백엔드 배포
	- 호스트/서비스: Render
	- 환경 변수:
		- `KAKAO_MOBILITY_REST_API_KEY=...`
		- `OPENAI_API_KEY=...`
		- `OPENAI_MODEL=...`
  - 베이스 디렉토리
    - backend
	- 배포/실행:
		- `uvicorn app.main:app --host 0.0.0.0 --port 8000`

- 프론트엔드 배포
	- 호스트/서비스: Netlify
	- 환경 변수:
		- `VITE_KAKAO_KEY=...`
		- `VITE_API_BASE_URL=https://your-backend.example.com`
  - 베이스 디렉토리
    - frontend
	- 빌드 & 배포 예시:
		- `npm run build`
		- 정적 파일을 호스팅 서비스에 배포하거나, CI/CD로 연결

팁: 배포 환경에서는 `VITE_API_BASE_URL`을 반드시 백엔드 도메인으로 설정하세요. Vite의 개발 프록시는 개발 환경 전용입니다.

## 주요 API

| Method | Endpoint | 설명 |
|---|---|---|
| GET | `/health` | 서버 상태 확인 |
| GET | `/api/places` | 장소 검색 및 필터링 |
| GET | `/api/places/{content_id}` | 장소 상세 조회(범위 검색 포함) |
| GET | `/api/posts` | 게시글 목록 조회 |
| GET | `/api/posts/{post_id}` | 게시글 상세 조회 |
| POST | `/api/posts` | 게시글 생성 |
| PUT | `/api/posts/{post_id}` | 게시글 수정 |
| DELETE | `/api/posts/{post_id}` | 게시글 삭제 |

## 장소 검색 예시

```text
/api/places?keyword=해운대
/api/places?category=숙박
/api/places?district_code=350
/api/places?min_lat=35.10&max_lat=35.20&min_lng=129.00&max_lng=129.20
```

## 여행 계획 저장

여행 계획은 백엔드 DB에 저장하지 않고 프론트엔드의 `sessionStorage`에 임시 저장합니다.

지원 기능:

- 계획 생성·조회·삭제
- 장소 추가·삭제
- 메모 및 체류 시간 수정
- 방문 순서 변경

`sessionStorage` 데이터는 새로고침 후에도 유지되지만 브라우저 탭을 닫으면 삭제됩니다.

## 테스트

```bash
cd backend
pip install pytest httpx
pytest -v
```

수동 확인:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/api/places?limit=5
```

## 주의사항

- FastAPI 서버는 `backend` 디렉토리에서 실행합니다.
- `backend/data/busan_tourism.db` 파일이 필요합니다.
- 프론트엔드와 백엔드를 동시에 실행해야 API 호출이 가능합니다.
- 기본 포트는 백엔드 `8000`, 프론트엔드 `5173`입니다.
