from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field


app = FastAPI(title="Elearning Course API")


courses_db = [
    {
        "id": 1,
        "course_name": "FastAPI Masterclass",
        "duration_hours": 32,
        "price": 1500000,
        "status": "active",
        "created_at": "2026-07-01T02:00:00Z",
    },
    {
        "id": 2,
        "course_name": "NextJS Next-Level",
        "duration_hours": 45,
        "price": 1800000,
        "status": "active",
        "created_at": "2026-07-01T03:15:00Z",
    },
]


class CourseCreate(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)


def get_timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_response(status_code, message, data, error, path):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": get_timestamp(),
        "path": path,
    }


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    detail = exc.detail

    return JSONResponse(
        status_code=exc.status_code,
        content=build_response(
            status_code=exc.status_code,
            message=detail["message"],
            data=None,
            error=detail["error"],
            path=str(request.url.path),
        ),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=build_response(
            status_code=422,
            message="Lỗi: Dữ liệu đầu vào không hợp lệ!",
            data=None,
            error=str(exc.errors()),
            path=str(request.url.path),
        ),
    )


@app.get("/courses")
def get_courses(request: Request):
    return build_response(
        status_code=200,
        message="Lấy danh sách khóa học thành công!",
        data=courses_db,
        error=None,
        path=str(request.url.path),
    )


@app.post("/courses", status_code=201)
def create_course(course: CourseCreate, request: Request):
    for item in courses_db:
        if item["course_name"].lower() == course.course_name.lower():
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Lỗi: Tên khóa học này đã tồn tại trong danh mục đào tạo!",
                    "error": "ERR-EDU-01: Course name duplicates an existing record in memory array.",
                },
            )

    new_id = max(item["id"] for item in courses_db) + 1

    new_course = {
        "id": new_id,
        "course_name": course.course_name,
        "duration_hours": course.duration_hours,
        "price": course.price,
        "status": "active",
        "created_at": get_timestamp(),
    }

    courses_db.append(new_course)

    return build_response(
        status_code=201,
        message="Tạo mới khóa học thành công!",
        data=new_course,
        error=None,
        path=str(request.url.path),
    )


@app.delete("/courses/{course_id}")
def delete_course(course_id: int, request: Request):
    for course in courses_db:
        if course["id"] == course_id:
            courses_db.remove(course)

            return build_response(
                status_code=200,
                message="Xóa khóa học thành công!",
                data=None,
                error=None,
                path=str(request.url.path),
            )

    raise HTTPException(
        status_code=404,
        detail={
            "message": "Lỗi: Không tìm thấy mã khóa học yêu cầu để xóa!",
            "error": "ERR-EDU-02: Target course ID can not be found.",
        },
    )