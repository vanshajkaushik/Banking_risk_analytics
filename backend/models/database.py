import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.config import settings

# Normalize database URL
db_url = settings.DATABASE_URL
if db_url.startswith("sqlite"):
    # Ensure SQLite directory exists
    db_path = db_url.replace("sqlite:///", "")
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(db_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initializes tables, indexes, and views from SQL DDL files."""
    sql_dir = Path(settings.SQL_DIR)
    with engine.connect() as conn:
        for sql_file in ["schema.sql", "indexes.sql", "views.sql"]:
            path = sql_dir / sql_file
            if path.exists():
                sql_content = path.read_text(encoding="utf-8")
                # Split commands cleanly
                statements = [s.strip() for s in sql_content.split(";") if s.strip()]
                for stmt in statements:
                    try:
                        conn.execute(text(stmt))
                    except Exception as e:
                        # Some index/view syntax might vary across dialect, ignore non-fatal
                        pass
        conn.commit()
