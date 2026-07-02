from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()

# Dữ liệu mẫu
courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

# Pydantic model cho yêu cầu dữ liệu
class CourseCreate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[float] = None,
    max_fee: Optional[float] = None
):
    filtered_courses = courses
    
    # Lọc theo keyword (tìm trong name hoặc code)
    if keyword:
        filtered_courses = [c for c in filtered_courses if keyword.lower() in c['name'].lower() or keyword.lower() in c['code'].lower()]
    
    # Lọc theo fee
    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c['fee'] >= min_fee]
    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c['fee'] <= max_fee]
        
    return filtered_courses

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate):
    # Kiểm tra trùng code
    if any(c['code'] == course.code for c in courses):
        raise HTTPException(status_code=400, detail="Course code already exists")
    
    new_id = len(courses) + 1
    new_course = course.dict()
    new_course['id'] = new_id
    courses.append(new_course)
    return new_course

@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    course = next((c for c in courses if c['id'] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course