# SQLAlchemy ORM 모델 정의
# 역할: Post 테이블 스키마 정의, 데이터베이스 구조

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from .database import Base


class Post(Base):
    """
    익명 게시판 게시물 모델
    
    컬럼:
    - id: 게시물 고유 ID (자동증가)
    - category: 카테고리 (관광지, 레포츠, 문화시설, 쇼핑, 숙박, 여행코스, 축제공연행사, 잡담)
    - title: 제목
    - content: 본문
    - author: 작성자명 (익명)
    - password: 삭제/수정용 비밀번호 (평문 저장)
    - created_at: 생성일시 (서버 자동 생성)
    - updated_at: 수정일시 (수정 시에만 갱신)
    """
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String, nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String, nullable=False)
    password = Column(String, nullable=False)  # 요구사항: 평문 저장/비교, 해싱 금지
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)
