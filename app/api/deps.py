from fastapi import Request
from app.core.db import AsyncDB

async def get_db(request: Request) -> AsyncDB:
    return request.app.state.db