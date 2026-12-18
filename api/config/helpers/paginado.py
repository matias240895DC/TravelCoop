from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

LIMITE_POR_DEFECTO = 10
LIMITE_MAXIMO = 100


def paginar(
    db: Session,
    consulta: Select[Any],
    limit: int = LIMITE_POR_DEFECTO,
    offset: int = 0,
) -> dict[str, Any]:
    """Pagina una consulta SELECT de SQLAlchemy usando limit y offset."""
    if limit < 1 or limit > LIMITE_MAXIMO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El parámetro 'limit' debe estar entre 1 y {LIMITE_MAXIMO}.",
        )

    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El parámetro 'offset' no puede ser negativo.",
        )

    # Se quita order_by al contar para evitar errores SQL en PostgreSQL con subconsultas.
    total = (
        db.scalar(
            select(func.count()).select_from(consulta.order_by(None).subquery())
        )
        or 0
    )

    items = list(db.scalars(consulta.limit(limit).offset(offset)))

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }
