# 데이터베이스 연결 및 SQLAlchemy 설정
# 역할: SQLite DB 연결, 세션 관리

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# .env에서 DATABASE_URL 읽기, 기본값: sqlite:///./Busan Full-Course.db
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./Busan Full-Course.db")

# SQLite 연결 설정 (check_same_thread=False는 SQLite의 멀티스레드 제약 해제)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ORM 베이스 클래스
Base = declarative_base()


def get_db():
    """
    의존성 주입용 DB 세션 생성기
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
