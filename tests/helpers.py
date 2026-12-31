from sqlmodel import Session, SQLModel

def insert_rows(db_session: Session, model: SQLModel):
    db_session.add(model)
    db_session.commit()