from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db
from pipeline.pipeline import run_pipeline

router = APIRouter(prefix="/pipeline", tags=["Pipeline Execution"])

@router.post("/run")
def trigger_pipeline(clean_run: bool = False):
    """Triggers the full Python/Pandas ETL and Risk Analytics pipeline."""
    try:
        result = run_pipeline(clean_run=clean_run)
        return {
            "status": "SUCCESS",
            "message": "Pipeline completed successfully.",
            "details": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")

@router.get("/history")
def get_pipeline_history(db: Session = Depends(get_db)):
    """Fetches the execution history of ETL pipeline runs."""
    rows = db.execute(text("SELECT * FROM pipeline_run_log ORDER BY started_at DESC LIMIT 10")).mappings().all()
    return {"runs": [dict(r) for r in rows]}
