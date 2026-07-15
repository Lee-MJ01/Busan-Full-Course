# 데이터베이스 연결 및 SQLAlchemy 설정
# 역할: SQLite DB 연결, 세션 관리

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "posts.db"
DATABASE_URL = f"sqlite:///{DB_PATH.resolve().as_posix()}"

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
