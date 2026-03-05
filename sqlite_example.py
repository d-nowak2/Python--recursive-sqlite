# schoolsystem_crud_with_class
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List

DB_PATH = Path(__file__).resolve().parent / "SchoolSystem.db"

@dataclass
class Course:
    Id: Optional[int]           # None when inserting (autoincrement)
    CourseId: str               # <= 10 chars
    CourseName: str             # <= 25 chars
    CourseDescription: str      # <= 255 chars
    Credits: int                # non-negative

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS Courses (
            Id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            CourseId           TEXT NOT NULL,
            CourseName         TEXT NOT NULL,
            CourseDescription  TEXT NOT NULL,
            Credits            INTEGER NOT NULL,
            CHECK(length(CourseId) <= 10),
            CHECK(length(CourseName) <= 25),
            CHECK(length(CourseDescription) <= 255),
            CHECK(Credits >= 0)
        );
        """)
        conn.commit()

# --- CRUD helpers that use Course objects ---

def create_course(course: Course) -> int:
    """Insert and return new Id. Expects course.Id is None."""
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO Courses (CourseId, CourseName, CourseDescription, Credits) VALUES (?, ?, ?, ?)",
            (course.CourseId, course.CourseName, course.CourseDescription, course.Credits)
        )
        conn.commit()
        return cur.lastrowid

def get_course_by_id(course_pk: int) -> Optional[Course]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM Courses WHERE Id = ?", (course_pk,)).fetchone()
        return Course(**row) if row else None

def get_course_by_courseid(course_id: str) -> Optional[Course]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM Courses WHERE CourseId = ?", (course_id,)).fetchone()
        return Course(**row) if row else None

def list_courses() -> List[Course]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM Courses ORDER BY Id").fetchall()
        return [Course(**r) for r in rows]

def update_course(course: Course) -> bool:
    """Update by primary key. Requires course.Id is not None."""
    if course.Id is None:
        raise ValueError("update_course requires course.Id to be set.")
    with get_conn() as conn:
        cur = conn.execute(
            """UPDATE Courses
               SET CourseId = ?, CourseName = ?, CourseDescription = ?, Credits = ?
               WHERE Id = ?""",
            (course.CourseId, course.CourseName, course.CourseDescription, course.Credits, course.Id),
        )
        conn.commit()
        return cur.rowcount == 1

def delete_course(course: Course) -> bool:
    """Delete by primary key from a Course object."""
    if course.Id is None:
        raise ValueError("delete_course requires course.Id to be set.")
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM Courses WHERE Id = ?", (course.Id,))
        conn.commit()
        return cur.rowcount == 1

# --- demo flow ---
if __name__ == "__main__":
    init_db()
    print(f"\nDatabase: {DB_PATH}")

    # C: Create (Id=None on insert)
    new_course = Course(
        Id=None,
        CourseId="CS101",
        CourseName="Intro to CS",
        CourseDescription="Foundations of computing, Python, and problem solving.",
        Credits=3
    )

    new_id = create_course(new_course)
    print(f"\nCreated Id={new_id}")

    # R: Read one + list
    c = get_course_by_id(new_id)
    print("\nget_course_by_id:", c)
    print("\nlist_courses:", list_courses())

    # U: Update by mutating the Course object then calling update_course
    c.CourseName = "Intro to Computer Science"
    c.CourseDescription = "Core concepts, Python basics, and algorithmic thinking."
    c.Credits = 4
    print("\nUpdated?", update_course(c))
    print("After update:", get_course_by_id(new_id))

    # D: Delete using the same Course object
    print("\nDeleted?", delete_course(c))
    print("After delete list:", list_courses())