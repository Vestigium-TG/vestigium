import uuid

from fastapi import APIRouter, Depends, HTTPException

from database import connect_db, current_timestamp
from models.investigation_model import InvestigationCreate, InvestigationUpdate
from services.auth_service import get_current_user_id

router = APIRouter(prefix="/investigations", tags=["investigations"])

VALID_INPUT_TYPES = {"url", "text"}
INITIAL_STATUS = "in_progress"


def validate_input_type(input_type: str) -> None:
    if input_type not in VALID_INPUT_TYPES:
        raise HTTPException(
            status_code=422, detail="input_type deve ser 'url' ou 'text'"
        )


@router.post("")
def create_investigation(
    data: InvestigationCreate, user_id: str = Depends(get_current_user_id)
):
    if not data.title.strip() or not data.original_content.strip():
        raise HTTPException(
            status_code=422, detail="title e original_content não podem estar vazios"
        )
    validate_input_type(data.input_type)

    conn = connect_db()
    cursor = conn.cursor()
    now = current_timestamp()
    investigation_id = uuid.uuid4()

    cursor.execute(
        """
        INSERT INTO investigations
        (id, user_id, title, input_type, original_content, status, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            str(investigation_id),
            user_id,
            data.title,
            data.input_type,
            data.original_content,
            INITIAL_STATUS,
            now,
            now,
        ),
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {
        "message": "Investigation created successfully",
        "id": str(investigation_id),
    }


@router.get("")
def list_investigations(user_id: str = Depends(get_current_user_id)):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, title, input_type, original_content, status, created_at, updated_at FROM investigations WHERE user_id = %s",
        (user_id,),
    )
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return [
        {
            "id": str(item[0]),
            "user_id": str(item[1]),
            "title": item[2],
            "input_type": item[3],
            "original_content": item[4],
            "status": item[5],
            "created_at": item[6],
            "updated_at": item[7],
        }
        for item in results
    ]


@router.get("/{investigation_id}")
def get_investigation(
    investigation_id: uuid.UUID, user_id: str = Depends(get_current_user_id)
):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, title, input_type, original_content, status, created_at, updated_at FROM investigations WHERE id = %s",
        (str(investigation_id),),
    )
    result = cursor.fetchone()

    cursor.execute(
        """
        SELECT
            c.id,
            c.investigation_id,
            c.source_id,
            c.text,
            c.relevance,
            c.created_at,
            (
                SELECT COUNT(*)
                FROM evidences e
                JOIN sources s
                    ON s.id = e.source_id
                    AND s.investigation_id = c.investigation_id
                WHERE e.claim_id = c.id
            ) AS evidence_count,
            EXISTS (
                SELECT 1
                FROM reflections r
                WHERE r.claim_id = c.id
            ) AS has_reflection
        FROM claims c
        WHERE c.investigation_id = %s
        ORDER BY c.created_at
        """,
        (str(investigation_id),),
    )
    claims = [
        {
            "id": str(i[0]),
            "investigation_id": str(i[1]),
            "source_id": str(i[2]) if i[2] else None,
            "text": i[3],
            "relevance": i[4],
            "created_at": i[5],
            "evidence_count": i[6],
            "has_reflection": i[7],
        }
        for i in cursor.fetchall()
    ]

    cursor.close()
    conn.close()

    if result is None:
        raise HTTPException(status_code=404, detail="Investigação não encontrada")
    if str(result[1]) != user_id:
        raise HTTPException(status_code=403, detail="Acesso negado")

    return {
        "id": str(result[0]),
        "user_id": str(result[1]),
        "title": result[2],
        "input_type": result[3],
        "original_content": result[4],
        "status": result[5],
        "created_at": result[6],
        "updated_at": result[7],
        "claims": claims,
    }


@router.patch("/{investigation_id}")
def update_investigation(
    investigation_id: uuid.UUID,
    data: InvestigationUpdate,
    user_id: str = Depends(get_current_user_id),
):
    if data.input_type is not None:
        validate_input_type(data.input_type)
    for field_name in ("title", "original_content"):
        value = getattr(data, field_name)
        if value is not None and not value.strip():
            raise HTTPException(
                status_code=422, detail=f"{field_name} não pode estar vazio"
            )
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id FROM investigations WHERE id = %s", (str(investigation_id),)
    )
    result = cursor.fetchone()
    if not result:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Investigação não encontrada")
    if str(result[0]) != user_id:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=403, detail="Acesso negado")

    fields = {
        k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None
    }
    fields["updated_at"] = current_timestamp()
    set_clause = ", ".join(f"{k} = %s" for k in fields)
    cursor.execute(
        f"UPDATE investigations SET {set_clause} WHERE id = %s",
        (*fields.values(), str(investigation_id)),
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Investigation updated successfully"}


@router.delete("/{investigation_id}")
def delete_investigation(
    investigation_id: uuid.UUID, user_id: str = Depends(get_current_user_id)
):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id FROM investigations WHERE id = %s", (str(investigation_id),)
    )
    result = cursor.fetchone()
    if not result:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Investigação não encontrada")
    if str(result[0]) != user_id:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=403, detail="Acesso negado")

    inv_id = str(investigation_id)
    for table in ["evidences", "questions", "reflections"]:
        cursor.execute(
            f"DELETE FROM {table} WHERE claim_id IN (SELECT id FROM claims WHERE investigation_id = %s)",
            (inv_id,),
        )
    for table in ["claims", "sources", "conclusions", "investigations"]:
        cursor.execute(
            f"DELETE FROM {table} WHERE investigation_id = %s"
            if table != "investigations"
            else f"DELETE FROM {table} WHERE id = %s",
            (inv_id,),
        )

    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Investigation deleted successfully"}
