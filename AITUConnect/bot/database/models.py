from sqlalchemy import Column, Integer, String, DateTime, Text, BigInteger, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime, timezone
from bot.config import config

class Base(DeclarativeBase):
    pass

class ParsedMessage(Base):
    __tablename__ = "parsed_messages"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, index=True)
    text = Column(Text)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    message_link = Column(String, nullable=True)

class ManualQA(Base):
    __tablename__ = "manual_qa"
    
    id = Column(Integer, primary_key=True)
    question = Column(String, index=True)
    answer = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

engine = create_async_engine(config.DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Create FTS5 virtual table for fast searching
        await conn.execute(text("CREATE VIRTUAL TABLE IF NOT EXISTS parsed_messages_fts USING fts5(text, content='parsed_messages', content_rowid='id');"))
        # Trigger to keep FTS index updated
        await conn.execute(text("""
            CREATE TRIGGER IF NOT EXISTS parsed_messages_ai AFTER INSERT ON parsed_messages BEGIN
                INSERT INTO parsed_messages_fts(rowid, text) VALUES (new.id, new.text);
            END;
        """))
