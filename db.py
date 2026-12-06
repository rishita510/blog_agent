import os
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

_pool = None

def pool():
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            os.environ["DATABASE_URL"], min_size=1, max_size=5,
            kwargs={"autocommit": True, "row_factory": dict_row, "prepare_threshold": 0},
        )
    return _pool

SCHEMA = [
    """
    create table if not exists blogs (
      id uuid primary key default gen_random_uuid(),
      user_id text not null,
      user_email text,
      topic text not null,
      thread_id text not null,
      status text not null default 'running',
      title text,
      content_md text,
      report jsonb,
      latency_s real,
      created_at timestamptz not null default now()
    )
    """,
    "create index if not exists blogs_user_created on blogs (user_id, created_at desc)",
]


def init_db():
    with pool().connection() as c:
        for stmt in SCHEMA:
            c.execute(stmt)

def create_run(user_id, email, topic, thread_id):
    with pool().connection() as c:
        return c.execute(
            "insert into blogs (user_id,user_email,topic,thread_id) values (%s,%s,%s,%s) returning id",
            (user_id, email, topic, thread_id),
        ).fetchone()["id"]

def set_status(blog_id, status):
    with pool().connection() as c:
        c.execute("update blogs set status=%s where id=%s", (status, blog_id))

def finish(blog_id, title, md, report, latency):
    with pool().connection() as c:
        c.execute(
            "update blogs set status='done', title=%s, content_md=%s, report=%s, latency_s=%s where id=%s",
            (title, md, Jsonb(report or {}), latency, blog_id),
        )

def list_blogs(user_id, limit=50):
    with pool().connection() as c:
        return c.execute(
            "select id,title,topic,created_at from blogs where user_id=%s and status='done' "
            "order by created_at desc limit %s", (user_id, limit)).fetchall()

def get_blog(user_id, blog_id):
    with pool().connection() as c:
        return c.execute(
            "select * from blogs where id=%s and user_id=%s", (blog_id, user_id)).fetchone()

def count_today(user_id):
    with pool().connection() as c:
        return c.execute(
            "select count(*) as n from blogs where user_id=%s and created_at > now() - interval '1 day'",
            (user_id,)).fetchone()["n"]