from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseSchema(BaseModel):
    code: str
    name: str = Field(min_length=1, description="Name cannot be empty")
    duration: int = Field(gt=0, description="Duration must be greater than 0")
    fee: float = Field(ge=0, description="Fee must be greater than or equal to 0")

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseSchema):
    if next((c for c in courses if c["code"].lower() == course.code.lower()), None):
        raise HTTPException(status_code=409, detail="Course code already exists")
    new_course = {
        "id": len(courses) + 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses.append(new_course)
    return {
        "message": "Create course successfully",
        "data": new_course
    }

@app.get("/courses")
def get_courses(
    keyword: str | None = Query(default=None),
    min_fee: float | None = Query(default=None),
    max_fee: float | None = Query(default=None)
):
    result = courses
    if keyword:
        result = [
            course for course in result
            if keyword.lower() in course["name"].lower()
            or keyword.lower() in course["code"].lower()
        ]
    if min_fee is not None:
        result = [course for course in result if course["fee"] >= min_fee]
    if max_fee is not None:
        result = [course for course in result if course["fee"] <= max_fee]
    return {
        "message": "Get courses successfully",
        "data": result
    }

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return {
        "message": "Get course successfully",
        "data": course
    }

@app.put("/courses/{course_id}")
def update_course(course_id: int, payload: CourseSchema):
    course = next((c for c in courses if c["id"] == course_id), None)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    duplicate = next((c for c in courses if c["code"].lower() == payload.code.lower()), None)
    if duplicate:
        raise HTTPException(status_code=409, detail="Course code already exists")
    course.update(payload.model_dump())
    course["id"] = course_id
    return {
        "message": "Update course successfully",
        "data": course
    }

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    courses.remove(course)
    return {
        "message": "Delete course successfully"
    }