import re
import logging
from sqlalchemy import select, text, or_
from bot.database.models import AsyncSessionLocal, ParsedMessage, ManualQA

class SearchService:
    @staticmethod
    async def find_manual_qa(query: str):
        async with AsyncSessionLocal() as session:
            # Simple partial match for manual QA
            stmt = select(ManualQA).where(ManualQA.question.ilike(f"%{query}%")).limit(1)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    @staticmethod
    async def search_messages(query: str, limit: int = 5):
        # Split into words and filter out short words
        words = [w for w in re.split(r'\W+', query.lower()) if len(w) > 2]
        
        async with AsyncSessionLocal() as session:
            # 1. Try FTS5 with OR condition
            if words:
                fts_query = " OR ".join(words)
                try:
                    sql = text("""
                        SELECT p.text, p.timestamp 
                        FROM parsed_messages_fts f
                        JOIN parsed_messages p ON f.rowid = p.id
                        WHERE parsed_messages_fts MATCH :query
                        ORDER BY rank
                        LIMIT :limit
                    """)
                    result = await session.execute(sql, {"query": fts_query, "limit": limit})
                    rows = result.all()
                    if rows:
                        logging.info(f"Search: FTS5 (OR) found {len(rows)} results for '{fts_query}'")
                        return rows
                except Exception as e:
                    logging.error(f"FTS5 Search error: {e}")

            # 2. Fallback: Simple LIKE search for each word
            if words:
                logging.info(f"Search: Falling back to keyword LIKE search")
                stmt = select(ParsedMessage.text, ParsedMessage.timestamp).where(
                    or_(*[ParsedMessage.text.ilike(f"%{w}%") for w in words])
                ).order_by(ParsedMessage.timestamp.desc()).limit(limit)
                result = await session.execute(stmt)
                rows = result.all()
                if rows:
                    return rows

            # 3. Final Fallback: Just get the last 5 messages as "recent context"
            logging.info("Search: No keywords matched. Retrieving last 5 messages.")
            stmt = select(ParsedMessage.text, ParsedMessage.timestamp).order_by(ParsedMessage.timestamp.desc()).limit(5)
            result = await session.execute(stmt)
            return result.all()

search_service = SearchService()
