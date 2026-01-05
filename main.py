from fastapi import FastAPI, status, Form, HTTPException
from typing import Annotated
from pydantic import BaseModel

app = FastAPI(
    title="Proj1",
    description="Testing my fastapi",
)

class FormData(BaseModel):
    username: str
    pasword: str
    model_config= {"extra": "forbid"}
items = {"foo": "The Foo Package"}
students ={
    1: {
        'name': "Tom",
        'age': 20
    },
    2: {
        'name': "Jerry",
        'age': 19
    }
}
class StudentModel(BaseModel):
    name: str
    age: int

class UpdateStudentModel(BaseModel):
    name: str | None = None
    age: int | None = None

@app.get('/')
async def index():
    return {"message": "main index pages"}

@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found", headers={"X-Error": "There goes an Error..."})
    return {"item": items[item_id]}

@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(name: str):
    return {"name": name}

@app.post('login')
async def login(data: Annotated[FormData, Form()]):
    return data

@app.get('/students/')
async def get_students():
    return students

@app.post('/create-student/{id}')
async def create_student(id: int, student: StudentModel):
    if id in students:
        raise HTTPException(status_code=400, detail="ID Already Exists")
    students[id]= student
    return students[id]

@app.put('/update-student/{id}')
async def update_student(id: int, student: UpdateStudentModel):
    if id not in students:
        raise HTTPException(status_code=404, detail="ID doesn't exist")
    # Only get fields that were actually provided
    update_data = student.model_dump(exclude_unset=True)

    # Update dictionary dynamically
    students[id].update(update_data)
    return students[id]

@app.delete('/delete-student/{id}')
async def delete_student(id: int):
    if id not in students:
        raise HTTPException(status_code=404, detail="ID doesn't exist")
    name = students[id]["name"]
    del students[id]
    return {"messsage": f"Student named {name} - deleted successfully."}