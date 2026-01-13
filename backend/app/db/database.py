"""
SQLite database for persisting assessments
"""

import sqlite3
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path


DB_PATH = Path(__file__).parent.parent.parent / "assessments.db"


def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database schema"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            assessment_id TEXT PRIMARY KEY,
            company_name TEXT NOT NULL,
            company_website TEXT,
            industry TEXT,
            status TEXT NOT NULL,
            assessment_type TEXT DEFAULT 'ai_readiness',
            overall_score REAL,
            overall_maturity_level TEXT,
            dimension_scores TEXT,
            research_summary TEXT,
            recommendations TEXT,
            consulting_opportunities TEXT,
            error TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Migration: Add assessment_type column if it doesn't exist
    cursor.execute("PRAGMA table_info(assessments)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'assessment_type' not in columns:
        cursor.execute("ALTER TABLE assessments ADD COLUMN assessment_type TEXT DEFAULT 'ai_readiness'")

    conn.commit()
    conn.close()


def save_assessment(assessment: Dict[str, Any]) -> None:
    """Save or update an assessment"""
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    cursor.execute("""
        INSERT OR REPLACE INTO assessments (
            assessment_id, company_name, company_website, industry,
            status, assessment_type, overall_score, overall_maturity_level,
            dimension_scores, research_summary, recommendations,
            consulting_opportunities, error, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            COALESCE((SELECT created_at FROM assessments WHERE assessment_id = ?), ?),
            ?
        )
    """, (
        assessment.get("assessment_id"),
        assessment.get("company_name"),
        assessment.get("company_website"),
        assessment.get("industry"),
        assessment.get("status"),
        assessment.get("assessment_type", "ai_readiness"),
        assessment.get("overall_score"),
        assessment.get("overall_maturity_level"),
        json.dumps(assessment.get("dimension_scores", {})),
        assessment.get("research_summary"),
        json.dumps(assessment.get("recommendations", [])),
        json.dumps(assessment.get("consulting_opportunities", [])),
        assessment.get("error"),
        assessment.get("assessment_id"),
        now,
        now
    ))

    conn.commit()
    conn.close()


def get_assessment(assessment_id: str) -> Optional[Dict[str, Any]]:
    """Get an assessment by ID"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM assessments WHERE assessment_id = ?",
        (assessment_id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row:
        return _row_to_dict(row)
    return None


def list_assessments(limit: int = 50) -> List[Dict[str, Any]]:
    """List all assessments, most recent first"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM assessments ORDER BY updated_at DESC LIMIT ?",
        (limit,)
    )

    rows = cursor.fetchall()
    conn.close()

    return [_row_to_dict(row) for row in rows]


def delete_assessment(assessment_id: str) -> bool:
    """Delete an assessment"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM assessments WHERE assessment_id = ?",
        (assessment_id,)
    )

    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()

    return deleted


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert a database row to a dictionary"""
    return {
        "assessment_id": row["assessment_id"],
        "company_name": row["company_name"],
        "company_website": row["company_website"],
        "industry": row["industry"],
        "status": row["status"],
        "assessment_type": row["assessment_type"] if "assessment_type" in row.keys() else "ai_readiness",
        "overall_score": row["overall_score"],
        "overall_maturity_level": row["overall_maturity_level"],
        "dimension_scores": json.loads(row["dimension_scores"]) if row["dimension_scores"] else {},
        "research_summary": row["research_summary"],
        "recommendations": json.loads(row["recommendations"]) if row["recommendations"] else [],
        "consulting_opportunities": json.loads(row["consulting_opportunities"]) if row["consulting_opportunities"] else [],
        "error": row["error"],
        "timestamp": row["created_at"]
    }


# Initialize database on module load
init_db()
