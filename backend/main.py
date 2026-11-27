from fastapi import Depends, FastAPI, HTTPException, Response
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import Base, engine, get_db
from backend.models import Element
from backend.schemas import ElementIn, ElementOut

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Element Explorer API")


def find_element(element_id: int, db: Session):
    element = db.get(Element, element_id)
    if element is None:
        raise HTTPException(status_code=404, detail="Element not found.")
    return element


def save_element(db: Session, element: Element):
    # Unique constraints prevent duplicate atomic numbers and symbols.
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Atomic number or symbol already exists.")
    db.refresh(element)
    return element


@app.get("/api/elements", response_model=list[ElementOut])
def get_elements(search: str = "", db: Session = Depends(get_db)):
    query = db.query(Element)
    if search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(or_(Element.name.ilike(pattern), Element.symbol.ilike(pattern)))
    return query.order_by(Element.atomic_number).all()


@app.get("/api/elements/{element_id}", response_model=ElementOut)
def get_element(element_id: int, db: Session = Depends(get_db)):
    return find_element(element_id, db)


@app.post("/api/elements", response_model=ElementOut, status_code=201)
def create_element(data: ElementIn, db: Session = Depends(get_db)):
    element = Element(**data.model_dump())
    db.add(element)
    return save_element(db, element)


@app.put("/api/elements/{element_id}", response_model=ElementOut)
def update_element(element_id: int, data: ElementIn, db: Session = Depends(get_db)):
    element = find_element(element_id, db)
    for field, value in data.model_dump().items():
        setattr(element, field, value)
    return save_element(db, element)


@app.delete("/api/elements/{element_id}", status_code=204)
def delete_element(element_id: int, db: Session = Depends(get_db)):
    element = find_element(element_id, db)
    db.delete(element)
    db.commit()
    return Response(status_code=204)
