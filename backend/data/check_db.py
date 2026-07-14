import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "busan_tourism.db"


def print_db_info(conn: sqlite3.Connection) -> None:
    print("=" * 80)
    print("1. 데이터베이스 기본 정보")
    print("=" * 80)

    print(f"DB 경로: {DB_PATH}")
    print(f"DB 파일 크기: {DB_PATH.stat().st_size:,} bytes")

    journal_mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]

    print(f"저널 모드: {journal_mode}")
    print(f"무결성 검사: {integrity}")


def print_table_list(conn: sqlite3.Connection) -> None:
    print("\n" + "=" * 80)
    print("2. 테이블 목록")
    print("=" * 80)

    tables = conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
        """
    ).fetchall()

    if not tables:
        print("테이블이 없습니다.")
        return

    for table in tables:
        print(f"- {table['name']}")


def print_table_schema(
    conn: sqlite3.Connection,
    table_name: str,
) -> None:
    print("\n" + "=" * 80)
    print(f"3. {table_name} 테이블 스키마")
    print("=" * 80)

    columns = conn.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    print(
        f"{'순서':<6}"
        f"{'컬럼명':<30}"
        f"{'타입':<12}"
        f"{'NULL 허용':<12}"
        f"{'기본값':<20}"
        f"{'PK'}"
    )
    print("-" * 100)

    for column in columns:
        nullable = "불가" if column["notnull"] else "허용"
        primary_key = "YES" if column["pk"] else ""
        default_value = (
            column["dflt_value"]
            if column["dflt_value"] is not None
            else ""
        )

        print(
            f"{column['cid']:<6}"
            f"{column['name']:<30}"
            f"{column['type']:<12}"
            f"{nullable:<12}"
            f"{str(default_value):<20}"
            f"{primary_key}"
        )


def print_create_table_sql(
    conn: sqlite3.Connection,
    table_name: str,
) -> None:
    print("\n" + "=" * 80)
    print("4. CREATE TABLE 문")
    print("=" * 80)

    result = conn.execute(
        """
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table'
          AND name = ?
        """,
        (table_name,),
    ).fetchone()

    if result:
        print(result["sql"])


def print_indexes(
    conn: sqlite3.Connection,
    table_name: str,
) -> None:
    print("\n" + "=" * 80)
    print("5. 인덱스 목록")
    print("=" * 80)

    indexes = conn.execute(
        f"PRAGMA index_list({table_name})"
    ).fetchall()

    if not indexes:
        print("인덱스가 없습니다.")
        return

    for index in indexes:
        index_name = index["name"]
        unique = "UNIQUE" if index["unique"] else "일반"

        print(f"\n- 인덱스명: {index_name}")
        print(f"  유형: {unique}")

        index_columns = conn.execute(
            f"PRAGMA index_info({index_name})"
        ).fetchall()

        column_names = [
            column["name"]
            for column in index_columns
        ]

        print(f"  컬럼: {', '.join(column_names)}")


def print_row_counts(conn: sqlite3.Connection) -> None:
    print("\n" + "=" * 80)
    print("6. 데이터 개수")
    print("=" * 80)

    total = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM tourism_places
        """
    ).fetchone()

    print(f"전체 데이터 수: {total['count']:,}건")

    rows = conn.execute(
        """
        SELECT
            content_type_id,
            content_type,
            COUNT(*) AS count
        FROM tourism_places
        GROUP BY content_type_id, content_type
        ORDER BY content_type_id
        """
    ).fetchall()

    print("\n유형별 데이터 수")

    for row in rows:
        print(
            f"- {row['content_type']:<10}"
            f"ID={row['content_type_id']:<3} "
            f"{row['count']:,}건"
        )


def print_sample_rows(
    conn: sqlite3.Connection,
    limit: int = 10,
) -> None:
    print("\n" + "=" * 80)
    print(f"7. 샘플 데이터 {limit}건")
    print("=" * 80)

    rows = conn.execute(
        """
        SELECT
            content_id,
            content_type,
            title,
            address1,
            address2,
            latitude,
            longitude,
            first_image
        FROM tourism_places
        ORDER BY content_type_id, title
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    for index, row in enumerate(rows, start=1):
        address = " ".join(
            part
            for part in [row["address1"], row["address2"]]
            if part
        )

        print(f"\n[{index}]")
        print(f"content_id  : {row['content_id']}")
        print(f"유형        : {row['content_type']}")
        print(f"이름        : {row['title']}")
        print(f"주소        : {address or '주소 없음'}")
        print(f"위도        : {row['latitude']}")
        print(f"경도        : {row['longitude']}")
        print(f"대표 이미지 : {row['first_image'] or '이미지 없음'}")


def print_random_rows(
    conn: sqlite3.Connection,
    limit: int = 5,
) -> None:
    print("\n" + "=" * 80)
    print(f"8. 무작위 데이터 {limit}건")
    print("=" * 80)

    rows = conn.execute(
        """
        SELECT
            content_id,
            title,
            content_type,
            address1,
            latitude,
            longitude
        FROM tourism_places
        ORDER BY RANDOM()
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    for row in rows:
        print(
            f"- [{row['content_type']}] "
            f"{row['title']} | "
            f"{row['address1'] or '주소 없음'} | "
            f"({row['latitude']}, {row['longitude']})"
        )


def search_places(
    conn: sqlite3.Connection,
    keyword: str,
    limit: int = 10,
) -> None:
    print("\n" + "=" * 80)
    print(f"9. 검색 결과: {keyword}")
    print("=" * 80)

    search_value = f"%{keyword}%"

    rows = conn.execute(
        """
        SELECT
            content_id,
            title,
            content_type,
            address1,
            latitude,
            longitude
        FROM tourism_places
        WHERE title LIKE ?
           OR address1 LIKE ?
        ORDER BY title
        LIMIT ?
        """,
        (search_value, search_value, limit),
    ).fetchall()

    if not rows:
        print("검색 결과가 없습니다.")
        return

    for row in rows:
        print(
            f"- [{row['content_type']}] "
            f"{row['title']} | "
            f"{row['address1'] or '주소 없음'}"
        )


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DB 파일을 찾을 수 없습니다: {DB_PATH}"
        )

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        print_db_info(conn)
        print_table_list(conn)
        print_table_schema(conn, "tourism_places")
        print_create_table_sql(conn, "tourism_places")
        print_indexes(conn, "tourism_places")
        print_row_counts(conn)
        print_sample_rows(conn, limit=10)
        print_random_rows(conn, limit=5)
        search_places(conn, keyword="해운대", limit=10)


if __name__ == "__main__":
    main()