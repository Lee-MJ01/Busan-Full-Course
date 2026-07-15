# FastAPI 메인 애플리케이션 및 라우팅
# 역할: 앱 설정, CORS 미들웨어, 5개 API 엔드포인트 구현

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.routers.places import router as places_router
from app.routers.routes import router as routes_router
from app.routers.chat import router as chat_router
import sys
from pathlib import Path

# 부모 디렉토리를 Python 경로에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request

from posts import crud, models
from posts.database import engine, get_db
from posts.schemas import PostCreate, PostUpdate, PostDelete, PostResponse, PostListResponse, VALID_CATEGORIES

# DB 테이블 자동 생성
models.Base.metadata.create_all(bind=engine)

# FastAPI 앱 초기화
app = FastAPI(
    title="Busan Full Course - 익명 게시판 API",
    description="익명 커뮤니티 게시판 API",
    version="0.1.0"
)

import os

frontend_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

production_origin = os.getenv("FRONTEND_ORIGINS")

if production_origin:
    frontend_origins.extend(
        origin.strip()
        for origin in production_origin.split(",")
        if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
print(
    "카카오 키 로드 여부:",
    bool(os.getenv("KAKAO_MOBILITY_REST_API_KEY")),
)

# CORS 미들웨어 설정
# 개발 환경: "*" 허용
# 배포 환경: Netlify, Render 도메인 지정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 중: 모든 도메인 허용 (배포 시 Netlify, Render 도메인으로 변경)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    places_router
)

app.include_router(
    chat_router
)

app.include_router(
    routes_router
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
):

    return JSONResponse(
        status_code=200,
        content={
            "message":"유효한 항목을 선택해주세요."
        }
    )

@app.get("/api/posts", response_model=list[PostListResponse])
def list_posts(
    category: str = Query(None, description="카테고리 필터 (선택사항)"),
    db: Session = Depends(get_db)
):
    """
    게시물 목록 조회 (최신순)
    
    Query Parameters:
    - category: 특정 카테고리만 필터 (선택사항)
    
    Returns:
    - 게시물 목록 (password 제외, 최신순)
    """
    posts = crud.get_posts(db, category=category)
    return posts


@app.get("/api/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    """
    게시물 상세 조회
    
    Path Parameters:
    - post_id: 게시물 ID
    
    Returns:
    - 게시물 정보 (password 제외)
    
    Status Codes:
    - 200: 성공
    - 404: 게시물 없음
    """
    db_post = crud.get_post(db, post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="게시물을 찾을 수 없습니다.")
    return db_post


@app.post("/api/posts", response_model=PostResponse, status_code=201)
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    """
    게시물 작성
    
    Request Body:
    - category: 카테고리 (필수, 8개 고정 목록)
    - title: 제목 (필수)
    - content: 본문 (필수)
    - author: 작성자명 (필수)
    - password: 비밀번호 (필수, 평문)
    
    Returns:
    - 생성된 게시물 정보 (password 제외)
    
    Status Codes:
    - 201: 생성 성공
    - 400: 유효하지 않은 카테고리 또는 필수 필드 누락
    """
    # 카테고리 검증
    if post.category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"유효하지 않은 카테고리입니다. 허용: {', '.join(VALID_CATEGORIES)}"
        )
    
    db_post = crud.create_post(db, post)
    return db_post


@app.put("/api/posts/{post_id}", response_model=PostResponse)
def update_post(post_id: int, post_update: PostUpdate, db: Session = Depends(get_db)):
    """
    게시물 수정 (비밀번호 검증)
    
    Path Parameters:
    - post_id: 게시물 ID
    
    Request Body:
    - title: 수정할 제목 (선택사항)
    - content: 수정할 본문 (선택사항)
    - password: 비밀번호 (필수 검증, 평문)
    
    Returns:
    - 수정된 게시물 정보 (password 제외)
    
    Status Codes:
    - 200: 수정 성공
    - 403: 비밀번호 불일치
    - 404: 게시물 없음
    """
    result = crud.update_post(db, post_id, post_update, post_update.password)
    
    if result is False:
        raise HTTPException(status_code=404, detail="게시물을 찾을 수 없습니다.")
    elif result is None:
        raise HTTPException(status_code=403, detail="비밀번호가 일치하지 않습니다.")
    
    return result


@app.delete("/api/posts/{post_id}", status_code=204)
def delete_post(post_id: int, delete_data: PostDelete, db: Session = Depends(get_db)):
    """
    게시물 삭제 (비밀번호 검증)
    
    Path Parameters:
    - post_id: 게시물 ID
    
    Request Body:
    - password: 비밀번호 (필수 검증, 평문)
    
    Status Codes:
    - 204: 삭제 성공 (응답 바디 없음)
    - 403: 비밀번호 불일치
    - 404: 게시물 없음
    """
    result = crud.delete_post(db, post_id, delete_data.password)
    
    if result is False:
        raise HTTPException(status_code=404, detail="게시물을 찾을 수 없습니다.")
    elif result is None:
        raise HTTPException(status_code=403, detail="비밀번호가 일치하지 않습니다.")


@app.get("/")
def root():
    """헬스 체크"""
    return {"message": "Busan Full Course 익명 게시판 API 실행 중"}

@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
    }