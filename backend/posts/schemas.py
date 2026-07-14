# Pydantic 요청/응답 스키마
# 역할: 요청 데이터 검증, 응답 직렬화 (password 제외)

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# 카테고리 고정 상수
VALID_CATEGORIES = [
    "관광지",
    "레포츠", 
    "문화시설",
    "쇼핑",
    "숙박",
    "여행코스",
    "축제공연행사",
    "잡담"
]


class PostCreate(BaseModel):
    """
    게시물 작성 요청 스키마
    필수 필드: category, title, content, author, password
    """
    category: str = Field(..., description="카테고리 (필수)")
    title: str = Field(..., min_length=1, description="제목 (필수)")
    content: str = Field(..., min_length=1, description="본문 (필수)")
    author: str = Field(..., min_length=1, description="작성자명 (필수)")
    password: str = Field(..., min_length=1, description="비밀번호 (필수)")


class PostUpdate(BaseModel):
    """
    게시물 수정 요청 스키마
    필수: title, content, password
    """
    title: Optional[str] = Field(None, description="수정할 제목")
    content: Optional[str] = Field(None, description="수정할 본문")
    password: str = Field(..., description="비밀번호 검증용 (필수)")


class PostDelete(BaseModel):
    """
    게시물 삭제 요청 스키마
    필수: password
    """
    password: str = Field(..., description="비밀번호 검증용 (필수)")


class PostResponse(BaseModel):
    """
    게시물 조회/응답 스키마
    password 필드는 제외
    """
    id: int
    category: str
    title: str
    content: str
    author: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # SQLAlchemy 모델 → Pydantic 변환


class PostListResponse(BaseModel):
    """
    게시물 목록 응답 스키마 (password 제외)
    """
    id: int
    category: str
    title: str
    author: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
