import asyncio
import json
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, Integer, String, BigInteger, func, TIMESTAMP, select
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from celery_config import celery

# 设置 Windows 系统的事件循环策略
if asyncio.get_event_loop_policy().__class__.__name__ != 'WindowsSelectorEventLoopPolicy':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# 数据库配置
async_engine = create_async_engine(
    "mysql+asyncmy://root:123456@127.0.0.1:3306/login_related",
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=5,
    max_overflow=5,
)

# 创建异步会话工厂
session_factory = async_sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=async_engine,
    expire_on_commit=False,
    class_=AsyncSession
)
# 基础模型类
Base = declarative_base()


async def db_getter() -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as session:
        try:
            await session.begin()
            yield session
        except Exception as e:
            if session.in_transaction():
                await session.rollback()
            raise e
        finally:
            if session.in_transaction():
                await session.commit()
            await session.close()


# 用户模型
class User(Base):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, comment='用户唯一标识')
    user_name: Mapped[str] = mapped_column(String(50), nullable=False, comment='用户名')
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, comment='用户邮箱')
    password: Mapped[str] = mapped_column(String(64), nullable=False, comment='用户密码哈希')
    role_id: Mapped[int] = mapped_column(BigInteger, comment='用户角色ID')
    is_deleted: Mapped[bool] = mapped_column(Integer, default=0, comment='用户是否被删除（0：否，1：是）')
    status: Mapped[str] = mapped_column(
        default="1",
        comment='用户状态（1：正常，2：已冻结，3：审核中，默认已冻结）'
    )
    # 更新时间，记录最后一次修改的时间戳
    update_ts: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now(),
        comment='更新时间'
    )
    create_ts: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now(),
        comment='创建时间'
    )


# Celery 任务
@celery.task
def export_users_to_json():
    async_engine = create_async_engine("mysql+asyncmy://root:111111@192.168.16.128:3306/login_related")
    session_factory = async_sessionmaker(bind=async_engine)

    async def _async_export():
        async with session_factory() as session:
            stmt = select(User.id, User.user_name, User.email)
            result = await session.execute(stmt)
            users = result.all()
            user_list = [{"id": u[0], "name": u[1], "email": u[2]} for u in users]
            with open('users.json', 'w') as f:
                json.dump(user_list, f, indent=4)
            return 'Users exported to users.json'

    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(_async_export())
        return result
    finally:
        # 显式关闭连接池（异步）
        async def _dispose():
            await async_engine.dispose()

        loop.run_until_complete(_dispose())  # 确保异步清理完成
        loop.close()
