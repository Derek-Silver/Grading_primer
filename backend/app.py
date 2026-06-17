from flask import Flask, jsonify, request
from flask_cors import CORS

import db

app = Flask(__name__)
CORS(app)

# Instructions:
# - Use the functions in backend/db.py in your implementation.
# - You are free to use additional data structures in your solution
# - You must define and tell your tutor one edge case you have devised and how you have addressed this

@app.route("/students")
def get_students():
    """
    Route to fetch all students from the database
    return: Array of student objects
    """
    students = db.get_all_students()
    return jsonify(students), 200


@app.route("/students", methods=["POST"])
def create_student():
    """
    Route to create a new student
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The created student if successful
    """
    student_data = request.json
        
    # validate required fields
    if not student_data or "name" not in student_data or "course" not in student_data:            
        return jsonify({"error": "Missing required fields: name and course"}), 404
    
    name = student_data.get("name", "").strip()
    course = student_data.get("course", "").strip()
    mark = student_data.get("mark", 0) 
    
    if not name or not course:
        return jsonify({"error": "Name and course cannot be empty"}), 404
        
    # Validate mark is an integer
    if not isinstance(mark, int) or mark < 0 or mark > 100:
        return jsonify({"error": "Mark must be an integer between 0 and 100"}), 404
        
    new_student = db.insert_student(name, course, mark)
    return jsonify(new_student), 200


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """
    Route to update student details by id
    param name: The name of the student (from request body)
    param course: The course the student is enrolled in (from request body)
    param mark: The mark the student received (from request body)
    return: The updated student if successful
    """
    # if student exists
    existing_student = db.get_student_by_id(student_id)
    if not existing_student:
        return jsonify({"error": "Student not found"}), 404
        
    student_data = request.json
    if not student_data:
        return jsonify({"error": "Request body is empty"}), 404
        
    name = student_data.get("name")
    course = student_data.get("course")
    mark = student_data.get("mark")
        
    # non-empty
    if name is not None and isinstance(name, str) and not name.strip():
        return jsonify({"error": "Name cannot be empty"}), 404
        
    if course is not None and isinstance(course, str) and not course.strip():
            return jsonify({"error": "Course cannot be empty"}), 404
        
    # mark in range
    if mark is not None and (not isinstance(mark, int) or mark < 0 or mark > 100):
        return jsonify({"error": "Mark must be an integer between 0 and 100"}), 404
        
    updated_student = db.update_student(student_id, name, course, mark)
    return jsonify(updated_student), 200
    


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """
    Route to delete student by id
    return: The deleted student
    """

    # if student exists
    existing_student = db.get_student_by_id(student_id)
    if not existing_student:
        return jsonify({"error": "Student not found"}), 404
        
    db.delete_student(student_id)
    return jsonify(existing_student), 200



@app.route("/stats")
def get_stats():
    """
    Route to show the stats of all student marks 
    return: An object with the stats (count, average, min, max)
    """
    
    students = db.get_all_students()
    marks = [ s["mark"] for s in students if s["mark"] is not None ]
    
    if not marks:
        return jsonify({
            "count": 0,
            "average": None,
            "min": None,
            "max": None
        }), 200

    return jsonify({
        "count": len(marks),
        "average": round(sum(marks) / len(marks), 2),
        "min": min(marks),
        "max": max(marks)
    }), 200


@app.route("/")
def health():
    """Health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
