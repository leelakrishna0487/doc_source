# Document extraction endpoints
from fastapi import APIRouter

router = APIRouter(prefix="/extraction", tags=["extraction"])

@router.get("/")
async def extraction_root():
    return {"message": "Document extraction endpoints"}