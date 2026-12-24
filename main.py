from fastapi import FastAPI,HTTPException  # type: ignore[import-not-found]
from pydantic import BaseModel  # type: ignore[import-not-found]
import mysql.connector  # pyright: ignore[reportMissingImports]

app = FastAPI()

class Students(BaseModel): # create class students to access its variables
    name : str
    email: str
    course :str

class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None

# Welcome endpoint
@app.get("/")
def greet():
    return {
        "message": "Welcome to FastAPI - Day1 - SQL"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    # health check api endpoint
    # return {
    #     "status": "healthy",
    #     "message": "FastAPI application is running successfully"
    # }

# database connectivity checkup api
    try:
        # Establish database connection
        connection = get_db_connection()

        # Check whether database is connected
        if connection.is_connected():
            return {
                "status": "success",
                "message": "MySQL connected successfully"
            }

    except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Function to establish MySQL connection
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        database="STUDENT_DB", # ALWAYS CHECK THE DATABASE NAME
        user="root",
        password="root"
    )

    return connection

# insert data into database , using post method in postman
# 201, status code for new resource created
@app.post("/students",status_code=201)
def create_students(students: Students):
    connection=get_db_connection()
    cursor=connection.cursor() # pointer to current reference in the database
    query="""
    INSERT INTO students(name,email,course)
    VALUES(%s, %s, %s)
    """
    values=(
        students.name,
        students.email,
        students.course
    )
    cursor.execute(query,values)
    connection.commit()
    student_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return{
        "message" : "Student created successfully...",
        "student_id" : student_id
    }

# read data from database , using get method in postman
# get : url / students / fetches all students data from database
@app.get("/students")
def get_students():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    query = "SELECT * FROM STUDENTS"
    cursor.execute(query)
    students=cursor.fetchall()
    cursor.close()
    connection.close()
    return{
        "students" : students
    }

# read data of a particular student , using get method is postman 
# get : url / students / student1 which you wnat to fetch
@app.get("/students/{student_id}")
def get_student(student_id: int):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary = True)
    query = "SELECT * FROM STUDENTS WHERE ID = %s"
    cursor.execute(query,(student_id,))
    students=cursor.fetchall()
    cursor.close()
    connection.close()
    if students is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found..."
        )

    return students
    
# update data of a particular students , using put method in postman
@app.put("/students/{student_id}")
def update_students(student_id: int, students: Students):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE students
        SET name = %s, email = %s, course = %s
        WHERE id = %s
    """

    values = (
        students.name,
        students.email,
        students.course,
        student_id
    )

    cursor.execute(query, values)
    connection.commit()

    update_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if update_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found..."
        )

    return {
        "message": "Student updated successfully..."
    }

# update data of all students , using patch method in postman
@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: StudentUpdate):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether the student exists
    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update name if provided
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name, student_id)
        )

    # Update email if provided
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email, student_id)
        )

    # Update course if provided
    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course = %s WHERE id = %s",
            (student.course, student_id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student details updated successfully"
    }

# delete data of students , using delete method in postman
@app.delete("/students/{student_id}")
def delete_students(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM students WHERE id = %s"

    cursor.execute(query, (student_id,))
    connection.commit()

    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found..."
        )

    return {
        "message": "Student deleted successfully..."
    }
