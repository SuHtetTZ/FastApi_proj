from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

class StudentBase(SQLModel):
    name: str = Field(index=True)
    age: int | None = Field(default=None, index=True)
class Student(StudentBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    password: str
class StudentPublic(StudentBase):
    id: int
class StudentCreate(StudentBase):
    password: str
class StudentUpdate(StudentBase):
    name: str| None = None
    age: int | None = None
    password: str | None = None

##
#sqlite_file_name = "database.db"
#sqlite_url = f"sqlite:///{sqlite_file_name}"

DATABASE_URL = ""

engine = create_engine(DATABASE_URL, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post('/student/', response_model=StudentPublic)
def create_student(student: StudentCreate, session: SessionDep):
    db_Student = Student.model_validate(student)
    session.add(db_Student)
    session.commit()
    session.refresh(db_Student)
    return db_Student

@app.get('/students', response_model=list[StudentPublic])
def all_students(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)]= 100
) -> list[Student]:
    students = session.exec(select(Student).offset(offset).limit(limit)).all()
    return students

@app.get('/students/{id}', response_model=StudentPublic)
def get_student(id: int, session: SessionDep):
    student = session.get(Student, id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student

@app.patch('/students/{id}', response_model=StudentPublic)
def update_student(id: int, student: StudentUpdate, session: SessionDep):
    student_db = session.get(Student, id)
    if not student_db:
        raise HTTPException(status_code=404, detail="Student not found.")
    student_update_data = student.model_dump(exclude_unset=True)
    student_db.sqlmodel_update(student_update_data)
    session.add(student_db)
    session.commit()
    session.refresh(student_db)
    return student_db

@app.delete('/students/{id}')
def delete_student(id: int, session: SessionDep):
    student = session.get(Student, id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    session.delete(student)
    session.commit()
    return {"OK": True}
