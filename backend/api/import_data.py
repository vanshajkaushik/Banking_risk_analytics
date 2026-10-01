import io
import json
from typing import Dict, Any, List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
import pandas as pd
from backend.models.database import get_db
from backend.schemas.schemas import ImportValidationResult, ImportRowError, ImportConfirmRequest
from pipeline.ingestion.loader import detect_entity_type
from pipeline.validation.validator import validate_dataset
from pipeline.cleaning.cleaner import (
    clean_customers_dataframe, clean_loans_dataframe,
    clean_deposits_dataframe, clean_credit_cards_dataframe,
    clean_transactions_dataframe
)
from pipeline.database.loader import bulk_insert_dataframe, log_data_quality_report
from pipeline.risk.scoring import compute_customer_risk_vectorized

router = APIRouter(prefix="/import", tags=["Data Import"])

@router.post("/validate", response_model=ImportValidationResult)
async def validate_import_file(file: UploadFile = File(...)):
    """
    Receives an uploaded CSV or Excel file, detects schema,
    performs row-by-row domain validation, and returns detailed rejection reasons.
    """
    contents = await file.read()
    filename = file.filename or "uploaded_file.csv"
    
    try:
        if filename.endswith((".csv", ".txt")):
            df = pd.read_csv(io.BytesIO(contents), encoding="utf-8-sig")
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload CSV or Excel.")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    # Standardize column headers
    df.columns = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
    entity = detect_entity_type(df.columns.tolist())
    
    if entity == "unknown":
        raise HTTPException(
            status_code=422,
            detail="Unrecognized banking schema. Headers must correspond to Customers, Loans, Deposits, Credit Cards, or Transactions."
        )

    valid_df, invalid_df, error_list, dup_count = validate_dataset(df, entity)

    # Convert errors for response
    error_models = [
        ImportRowError(
            row_number=e.row_number,
            field=e.field,
            value=e.value,
            reason=e.reason
        )
        for e in error_list[:50]  # First 50 errors for display
    ]

    # Convert preview records
    preview_sample = valid_df.head(10).to_dict(orient="records")
    # Clean datetime objects for JSON serialization
    for row in preview_sample:
        for k, v in row.items():
            if pd.isna(v):
                row[k] = None
            elif hasattr(v, "isoformat"):
                row[k] = v.isoformat()

    return ImportValidationResult(
        file_name=filename,
        detected_entity=entity,
        total_rows=len(df),
        valid_rows=len(valid_df),
        invalid_rows=len(invalid_df),
        duplicate_rows=dup_count,
        warning_count=dup_count,
        errors_sample=error_models,
        preview_valid_sample=preview_sample,
        can_commit=len(valid_df) > 0
    )

@router.post("/confirm")
def confirm_import(request: ImportConfirmRequest, db: Session = Depends(get_db)):
    """
    Commits validated banking records into the database and refreshes analytical risk models.
    """
    if not request.valid_records:
        raise HTTPException(status_code=400, detail="No valid records provided for commit.")

    df = pd.DataFrame(request.valid_records)
    entity = request.entity_type.lower()
    
    table_map = {
        "customers": ("dim_customer", clean_customers_dataframe),
        "loans": ("fact_loan", clean_loans_dataframe),
        "deposits": ("fact_deposit", clean_deposits_dataframe),
        "credit_cards": ("fact_credit_card", clean_credit_cards_dataframe),
        "transactions": ("fact_transaction", clean_transactions_dataframe)
    }
    
    if entity not in table_map:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {entity}")

    table_name, cleaner_func = table_map[entity]
    cleaned_df = cleaner_func(df)

    try:
        inserted = bulk_insert_dataframe(cleaned_df, table_name)
        log_data_quality_report(
            file_name=request.file_name,
            total=len(df),
            valid=inserted,
            duplicates=0,
            invalid=0,
            details=f"Committed {inserted} valid records into {table_name}"
        )
        return {
            "status": "SUCCESS",
            "message": f"Successfully imported {inserted:,} records into {table_name}.",
            "table": table_name,
            "records_count": inserted
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database commit error: {str(e)}")
