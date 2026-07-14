# CRUD 비즈니스 로직
# 역할: 게시물 생성, 조회, 수정, 삭제 기능 구현

from datetime import datetime
from sqlalchemy.orm import Session
from .models import Post
from .schemas import PostCreate, PostUpdate


def create_post(db: Session, post: PostCreate):
    """
    새 게시물 생성
    
    Args:
        db: 데이터베이스 세션
        post: 게시물 작성 데이터 (category, title, content, author, password)
    
    Returns:
        생성된 Post 객체
    """
    db_post = Post(
        category=post.category,
        title=post.title,
        content=post.content,
        author=post.author,
        password=post.password,  # 요구사항: 평문 저장/비교, 해싱 금지
        created_at=datetime.utcnow()
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def get_posts(db: Session, category: str = None):
    """
    게시물 목록 조회 (최신순, 카테고리 필터 가능)
    
    Args:
        db: 데이터베이스 세션
        category: 필터링할 카테고리 (선택사항, None이면 전체)
    
    Returns:
        Post 객체 리스트 (최신순)
    """
    query = db.query(Post)
    
    # 카테고리 필터
    if category:
        query = query.filter(Post.category == category)
    
    # 최신순 정렬
    return query.order_by(Post.created_at.desc()).all()


def get_post(db: Session, post_id: int):
    """
    특정 게시물 상세 조회
    
    Args:
        db: 데이터베이스 세션
        post_id: 게시물 ID
    
    Returns:
        Post 객체 또는 None (없으면)
    """
    return db.query(Post).filter(Post.id == post_id).first()


def update_post(db: Session, post_id: int, post_update: PostUpdate, password: str):
    """
    게시물 수정 (비밀번호 검증 필수)
    
    Args:
        db: 데이터베이스 세션
        post_id: 게시물 ID
        post_update: 수정할 데이터 (title, content, password)
        password: 요청 body의 password (검증용)
    
    Returns:
        수정된 Post 객체 (성공), None (비밀번호 불일치), False (게시물 없음)
    """
    db_post = db.query(Post).filter(Post.id == post_id).first()
    
    if not db_post:
        return False  # 404: 게시물 없음
    
    # 비밀번호 검증 (평문 비교)
    if db_post.password != password:  # 요구사항: 평문 저장/비교, 해싱 금지
        return None  # 403: 비밀번호 불일치
    
    # 제목, 본문 수정
    if post_update.title is not None:
        db_post.title = post_update.title
    if post_update.content is not None:
        db_post.content = post_update.content
    
    # updated_at 갱신
    db_post.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_post)
    return db_post


def delete_post(db: Session, post_id: int, password: str):
    """
    게시물 삭제 (비밀번호 검증 필수)
    
    Args:
        db: 데이터베이스 세션
        post_id: 게시물 ID
        password: 요청 body의 password (검증용)
    
    Returns:
        True (삭제 성공), None (비밀번호 불일치), False (게시물 없음)
    """
    db_post = db.query(Post).filter(Post.id == post_id).first()
    
    if not db_post:
        return False  # 404: 게시물 없음
    
    # 비밀번호 검증 (평문 비교)
    if db_post.password != password:  # 요구사항: 평문 저장/비교, 해싱 금지
        return None  # 403: 비밀번호 불일치
    
    db.delete(db_post)
    db.commit()
    return True
