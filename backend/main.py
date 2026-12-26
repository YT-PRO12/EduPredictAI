from datetime import datetime
import json
from backend.assessments import create_assessment, get_status, get_monitoring_frequency
from backend.probability import normalize_probability
from backend.pagination import decode_assessment_cursor, encode_assessment_cursor

from fastapi import FastAPI, Body, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.database import (
    initialize_database,
    get_all_assessments,
    get_student_assessments,
    get_student_assessments_page,
    initialize_interventions_table,
    save_student_interventions,
    get_student_interventions,
)

from backend.model import (
    model,
    predict_dropout,
    generate_intervention_plan,
)

from backend.explainability import (
    explain_student,
)


app = FastAPI(
    title="EduPredict AI",
    description="Explainable student dropout early-warning API",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

initialize_database()
initialize_interventions_table()


def normalize_student_data(data: dict):
    mapping = {
        "marital_status":
            "Marital status",

        "application_mode":
            "Application mode",

        "application_order":
            "Application order",

        "course":
            "Course",

        "daytime_evening_attendance":
            "Daytime/evening attendance",

        "previous_qualification":
            "Previous qualification",

        "previous_qualification_grade":
            "Previous qualification (grade)",

        "nacionality":
            "Nacionality",

        "mothers_qualification":
            "Mother's qualification",

        "fathers_qualification":
            "Father's qualification",

        "mothers_occupation":
            "Mother's occupation",

        "fathers_occupation":
            "Father's occupation",

        "admission_grade":
            "Admission grade",

        "displaced":
            "Displaced",

        "educational_special_needs":
            "Educational special needs",

        "debtor":
            "Debtor",

        "tuition_fees_up_to_date":
            "Tuition fees up to date",

        "gender":
            "Gender",

        "scholarship_holder":
            "Scholarship holder",

        "age_at_enrollment":
            "Age at enrollment",

        "international":
            "International",

        "unemployment_rate":
            "Unemployment rate",

        "inflation_rate":
            "Inflation rate",

        "gdp":
            "GDP",
    }

    normalized = {}

    for key, value in data.items():
        if key in mapping:
            normalized[mapping[key]] = value
        else:
            normalized[key] = value

    return normalized


def get_risk_level(probability: float):
    if probability >= 0.60:
        return "HIGH"

    if probability >= 0.40:
        return "MEDIUM"

    return "LOW"


def normalize_risk_factors(factors):
    if not factors:
        return []

    result = []

    for factor in factors:
        if not isinstance(
            factor,
            dict,
        ):
            continue

        feature = factor.get(
            "feature",
            "Unknown factor",
        )

        contribution = factor.get(
            "contribution",
            0,
        )

        try:
            contribution = float(
                contribution
            )
        except (
            TypeError,
            ValueError,
        ):
            contribution = 0.0

        if contribution > 0:
            direction = "increases_risk"

        elif contribution < 0:
            direction = "decreases_risk"

        else:
            direction = factor.get(
                "direction",
                "decreases_risk",
            )

        result.append(
            {
                "feature":
                    str(feature),

                "contribution":
                    round(
                        contribution,
                        4,
                    ),

                "direction":
                    direction,
            }
        )

    return result


def fallback_interventions(
    risk_level: str,
    student_data: dict,
):
    if risk_level == "HIGH":
        return [
            "Academic mentoring",
            "Tuition-support review",
            "Review scholarship or financial-aid eligibility",
        ]

    if risk_level == "MEDIUM":
        return [
            "Academic progress check-in",
            "Faculty mentoring",
        ]

    return [
        "Routine academic monitoring"
    ]


@app.get("/")
def root():
    return {
        "message":
            "EduPredict AI backend is running",

        "status":
            "online",

        "docs":
            "/docs",
    }


@app.get("/health")
def health():
    return {
        "status":
            "healthy"
    }


@app.post("/predict")
def predict(
    student_data: dict = Body(...)
):
    try:
        normalized_data = (
            normalize_student_data(
                student_data
            )
        )

        probability = predict_dropout(
            normalized_data
        )

        probability = (
            normalize_probability(
                probability
            )
        )

        risk_level = get_risk_level(
            probability
        )

        risk_factors = []

        try:
            risk_factors = (
                explain_student(
                    model,
                    normalized_data,
                )
            )

        except Exception as error:
            print(
                "SHAP ERROR:",
                repr(error),
            )

            risk_factors = []

        risk_factors = (
            normalize_risk_factors(
                risk_factors
            )
        )

        interventions = []

        try:
            interventions = (
                generate_intervention_plan(
                    normalized_data,
                    risk_level,
                )
            )

        except TypeError:
            try:
                interventions = (
                    generate_intervention_plan(
                        normalized_data
                    )
                )

            except Exception as error:
                print(
                    "INTERVENTION ERROR:",
                    repr(error),
                )

        except Exception as error:
            print(
                "INTERVENTION ERROR:",
                repr(error),
            )

        if not interventions:
            interventions = (
                fallback_interventions(
                    risk_level,
                    normalized_data,
                )
            )

        return {
            "dropout_probability":
                round(
                    probability,
                    4,
                ),

            "dropout_probability_percent":
                round(
                    probability * 100,
                    2,
                ),

            "risk_level":
                risk_level,

            "risk_factors":
                risk_factors,

            "interventions":
                interventions,

            "monitoring":
                get_monitoring_frequency(
                    risk_level
                ),
        }

    except Exception as error:
        print(
            "PREDICTION ERROR:",
            repr(error),
        )

        return {
            "error":
                "Prediction failed.",

            "detail":
                "Internal prediction error.",
        }


@app.post("/assessments")
def save_assessment(data: dict = Body(...)):
    return create_assessment(data)


def deserialize_assessment_rows(rows):
    results = []
    for row in rows:
        item = dict(row)
        for field, fallback in (
            ("risk_factors", "[]"),
            ("interventions", "[]"),
            ("student_data", "{}"),
        ):
            try:
                item[field] = json.loads(item.get(field, fallback))
            except (TypeError, ValueError):
                item[field] = [] if fallback == "[]" else {}
        results.append(item)
    return results


@app.get("/assessments")
def get_assessments():
    return deserialize_assessment_rows(get_all_assessments())


@app.get("/students/{student_id}/assessments")
def get_student_history(student_id: str):
    return deserialize_assessment_rows(get_student_assessments(student_id))


@app.get("/students/{student_id}/assessments/page")
def get_student_history_page(
    student_id: str,
    limit: int = Query(50, ge=1, le=100),
    cursor: str | None = None,
):
    try:
        after = decode_assessment_cursor(cursor, student_id)
    except ValueError as error:
        raise HTTPException(status_code=422, detail="Invalid assessment history cursor") from error

    rows, has_more = get_student_assessments_page(
        student_id,
        limit=limit,
        after=after,
    )
    items = deserialize_assessment_rows(rows)
    next_cursor = None
    if has_more and rows:
        last = rows[-1]
        next_cursor = encode_assessment_cursor(student_id, last["created_at"], last["id"])

    return {
        "items": items,
        "pagination": {
            "limit": limit,
            "has_more": has_more,
            "next_cursor": next_cursor,
        },
    }


@app.get(
    "/students/{student_id}/interventions"
)
def get_interventions(
    student_id: str,
):
    return get_student_interventions(
        student_id
    )


@app.post(
    "/students/{student_id}/interventions"
)
def save_interventions(
    student_id: str,
    data: list = Body(...),
):
    try:
        save_student_interventions(
            student_id,
            data,
        )

        return {
            "message":
                "Interventions saved successfully",

            "student_id":
                student_id,
        }

    except Exception as error:
        return {
            "error":
                "Could not save interventions.",

            "detail":
                str(error),
        }