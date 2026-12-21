from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Any
import json
import sqlite3
from datetime import datetime, timezone

from emission_factors import EMISSION_FACTORS
from ai_engine import generate_investigation_insights


# ---------------------------------------------------------
# APP CONFIGURATION
# ---------------------------------------------------------

app = FastAPI(
    title="CarbonLens API",
    description="Carbon Investigation and AI Analysis Engine",
    version="1.5.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ---------------------------------------------------------
# SQLITE HISTORY DATABASE
# ---------------------------------------------------------

DATABASE_PATH = Path(__file__).with_name("carbonlens.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS investigation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                activity_name TEXT NOT NULL,
                quantity REAL,
                quantity_unit TEXT,
                emissions_kg_co2e REAL,
                result_unit TEXT,
                status TEXT NOT NULL,
                details_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


initialize_database()


def history_row_to_dict(row):
    item = dict(row)
    try:
        item["details"] = json.loads(item.pop("details_json") or "{}")
    except (TypeError, json.JSONDecodeError):
        item["details"] = {}
    return item


# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class CalculationRequest(BaseModel):
    activity_id: str
    quantity: float = Field(gt=0)


class AIAnalysisRequest(BaseModel):
    activity_id: str
    quantity: float = Field(gt=0)


class ServiceSCIRequest(BaseModel):
    energy_kwh: float = Field(gt=0)
    grid_intensity_kg_co2e_per_kwh: float = Field(gt=0)
    functional_units: float = Field(gt=0)
    functional_unit_name: str = Field(min_length=1, max_length=100)
    embodied_emissions_kg_co2e: float | None = Field(default=None, ge=0)
    grid_intensity_source: str = Field(min_length=1, max_length=300)
    embodied_emissions_source: str | None = Field(default=None, max_length=300)


class HistoryCreateRequest(BaseModel):
    category: str = Field(min_length=1, max_length=50)
    activity_name: str = Field(min_length=1, max_length=200)
    quantity: float | None = None
    quantity_unit: str | None = Field(default=None, max_length=80)
    emissions_kg_co2e: float | None = Field(default=None, ge=0)
    result_unit: str | None = Field(default="kg CO2e", max_length=80)
    status: str = Field(default="Completed", min_length=1, max_length=100)
    details: dict[str, Any] = Field(default_factory=dict)


# ---------------------------------------------------------
# BASIC ROUTES
# ---------------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to CarbonLens API",
        "status": "online",
        "version": "1.5.0"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "CarbonLens",
        "database": "connected"
    }


@app.get("/api/factors")
def get_factors():
    return EMISSION_FACTORS


# ---------------------------------------------------------
# INVESTIGATION HISTORY ROUTES
# ---------------------------------------------------------

@app.post("/api/history", status_code=201)
def create_history_record(request: HistoryCreateRequest):
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with get_db_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO investigation_history (
                    category,
                    activity_name,
                    quantity,
                    quantity_unit,
                    emissions_kg_co2e,
                    result_unit,
                    status,
                    details_json,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request.category,
                    request.activity_name,
                    request.quantity,
                    request.quantity_unit,
                    request.emissions_kg_co2e,
                    request.result_unit,
                    request.status,
                    json.dumps(request.details),
                    created_at
                )
            )
            connection.commit()
            record_id = cursor.lastrowid

            row = connection.execute(
                "SELECT * FROM investigation_history WHERE id = ?",
                (record_id,)
            ).fetchone()

        return history_row_to_dict(row)

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Could not save the investigation history record."
        )


@app.get("/api/history")
def get_history(category: str | None = None, limit: int = 100):
    limit = max(1, min(limit, 500))

    try:
        with get_db_connection() as connection:
            if category:
                rows = connection.execute(
                    """
                    SELECT * FROM investigation_history
                    WHERE lower(category) = lower(?)
                    ORDER BY created_at DESC, id DESC
                    LIMIT ?
                    """,
                    (category, limit)
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM investigation_history
                    ORDER BY created_at DESC, id DESC
                    LIMIT ?
                    """,
                    (limit,)
                ).fetchall()

        return {
            "count": len(rows),
            "records": [history_row_to_dict(row) for row in rows]
        }

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve investigation history."
        )


@app.delete("/api/history/{record_id}")
def delete_history_record(record_id: int):
    try:
        with get_db_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM investigation_history WHERE id = ?",
                (record_id,)
            )
            connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="History record not found."
            )

        return {
            "message": "History record deleted.",
            "id": record_id
        }

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Could not delete the history record."
        )


@app.delete("/api/history")
def clear_history():
    try:
        with get_db_connection() as connection:
            cursor = connection.execute("DELETE FROM investigation_history")
            connection.commit()

        return {
            "message": "Investigation history cleared.",
            "deleted_count": cursor.rowcount
        }

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Could not clear investigation history."
        )


# ---------------------------------------------------------
# VERIFIED EMISSION FACTOR CALCULATION
# ---------------------------------------------------------

def get_verified_calculation(activity_id, quantity):
    factor_record = next(
        (
            item for item in EMISSION_FACTORS
            if item["id"] == activity_id
        ),
        None
    )

    if factor_record is None:
        raise HTTPException(
            status_code=404,
            detail="Emission factor not found."
        )

    if factor_record["status"] != "Verified":
        raise HTTPException(
            status_code=409,
            detail="Calculation unavailable. This emission factor is not verified."
        )

    factor = factor_record["factor"]

    if factor is None:
        raise HTTPException(
            status_code=409,
            detail="No numerical emission factor is available."
        )

    emissions = round(quantity * factor, 4)
    return factor_record, emissions


@app.post("/api/calculate")
def calculate(request: CalculationRequest):
    factor_record, emissions = get_verified_calculation(
        request.activity_id,
        request.quantity
    )

    return {
        "activity": factor_record["name"],
        "quantity": request.quantity,
        "unit": factor_record["unit"],
        "emission_factor": factor_record["factor"],
        "factor_unit": factor_record["factor_unit"],
        "gas": factor_record["gas"],
        "emissions": emissions,
        "result_unit": "kg " + factor_record["gas"],
        "source": factor_record["source"],
        "source_url": factor_record.get("source_url"),
        "reporting_year": factor_record.get("reporting_year"),
        "status": "Verified"
    }


# ---------------------------------------------------------
# SERVICE CARBON INTENSITY (SCI) CALCULATION
# ---------------------------------------------------------

@app.post("/api/services/sci/calculate")
def calculate_service_sci(request: ServiceSCIRequest):
    operational_emissions = (
        request.energy_kwh *
        request.grid_intensity_kg_co2e_per_kwh
    )

    if request.embodied_emissions_kg_co2e is None:
        total_emissions = None
        sci_intensity = None
        status = "Operational-only estimate"
    else:
        total_emissions = (
            operational_emissions +
            request.embodied_emissions_kg_co2e
        )
        sci_intensity = total_emissions / request.functional_units
        status = "SCI inputs provided"

    operational_intensity = (
        operational_emissions / request.functional_units
    )

    return {
        "service": "Software or cloud service",
        "energy_consumption_kwh": request.energy_kwh,
        "grid_intensity_kg_co2e_per_kwh":
            request.grid_intensity_kg_co2e_per_kwh,
        "operational_emissions_kg_co2e":
            round(operational_emissions, 4),
        "embodied_emissions_kg_co2e":
            request.embodied_emissions_kg_co2e,
        "total_emissions_kg_co2e":
            round(total_emissions, 4)
            if total_emissions is not None else None,
        "functional_units": request.functional_units,
        "functional_unit_name": request.functional_unit_name,
        "operational_intensity_kg_co2e_per_functional_unit":
            round(operational_intensity, 6),
        "sci_intensity_kg_co2e_per_functional_unit":
            round(sci_intensity, 6)
            if sci_intensity is not None else None,
        "formula": "SCI = ((E x I) + M) / R",
        "grid_intensity_source": request.grid_intensity_source,
        "embodied_emissions_source":
            request.embodied_emissions_source,
        "status": status,
        "scope_note": (
            "Operational-only estimate. Embodied emissions are excluded."
            if request.embodied_emissions_kg_co2e is None
            else
            "Both operational and embodied emissions are included "
            "using the supplied inputs."
        )
    }


# ---------------------------------------------------------
# AI INVESTIGATION ANALYSIS
# ---------------------------------------------------------

@app.post("/api/ai/analyze")
def analyze_with_ai(request: AIAnalysisRequest):
    factor_record, emissions = get_verified_calculation(
        request.activity_id,
        request.quantity
    )

    try:
        insights = generate_investigation_insights(
            activity=factor_record["name"],
            quantity=request.quantity,
            emissions=emissions,
            unit=factor_record["unit"],
            gas=factor_record["gas"],
            emission_factor=factor_record["factor"],
            factor_unit=factor_record["factor_unit"],
            source=factor_record["source"]
        )

        return {
            "activity": factor_record["name"],
            "quantity": request.quantity,
            "emission_factor": factor_record["factor"],
            "factor_unit": factor_record["factor_unit"],
            "gas": factor_record["gas"],
            "emissions": emissions,
            "unit": "kg " + factor_record["gas"],
            "source": factor_record["source"],
            "source_url": factor_record.get("source_url"),
            "reporting_year": factor_record.get("reporting_year"),
            "ai_insights": insights,
            "factor_status": "Verified"
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Gemini AI analysis failed. Check the API configuration and try again."
        )
