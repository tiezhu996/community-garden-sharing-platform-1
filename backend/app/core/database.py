import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def _build_database_url() -> str:
    """构造数据库连接串。

    优先使用显式的 DATABASE_URL（部署时由 docker-compose 注入），
    其次根据 DB_HOST 等分项变量拼接 PostgreSQL 连接串，
    本地无数据库时回退到 SQLite 文件，保证接口与测试可独立运行。
    """
    explicit = os.getenv("DATABASE_URL")
    if explicit:
        # psycopg2 不识别 `?schema=public` 之类的查询参数，这里剥离掉。
        url = explicit.split("?", 1)[0]
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url

    host = os.getenv("DB_HOST")
    if host:
        user = os.getenv("DB_USER", "app")
        password = os.getenv("DB_PASSWORD", "app_pwd")
        port = os.getenv("DB_PORT", "5432")
        name = os.getenv("DB_NAME", "app")
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"

    sqlite_path = os.getenv("SQLITE_PATH", os.path.join(os.getcwd(), "app.db"))
    return f"sqlite:///{sqlite_path}"


DATABASE_URL = _build_database_url()

_engine_kwargs = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite"):
    # check_same_thread=False 允许多线程共享连接；timeout 设置 busy_timeout，
    # 让并发写入相互等待而不是直接抛 "database is locked"。
    _engine_kwargs["connect_args"] = {"check_same_thread": False, "timeout": 30}

engine = create_engine(DATABASE_URL, **_engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
