import json
import os
from uuid import uuid4

from flask import Flask, jsonify, request


DEFAULT_DATA_FILE = "courses.json"


def create_app(data_file_path=None):
    app = Flask(__name__)
    data_file = data_file_path or DEFAULT_DATA_FILE

    def load_courses():
        if not os.path.exists(data_file):
            return []

        with open(data_file, "r", encoding="utf-8") as handle:
            return json.load(handle)

    def save_courses(courses):
        with open(data_file, "w", encoding="utf-8") as handle:
            json.dump(courses, handle, indent=2)
            handle.write("\n")

    @app.route("/courses", methods=["GET"])
    def list_courses():
        courses = load_courses()
        return jsonify(courses), 200

    @app.route("/courses", methods=["POST"])
    def create_course():
        payload = request.get_json(silent=True) or {}

        required_fields = ["course_name", "description", "target_completion_date", "status"]
        missing_fields = [field for field in required_fields if not payload.get(field)]
        if missing_fields:
            return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400

        course = {
            "id": str(uuid4()),
            "course_name": payload["course_name"],
            "description": payload["description"],
            "target_completion_date": payload["target_completion_date"],
            "status": payload["status"],
        }

        courses = load_courses()
        courses.append(course)
        save_courses(courses)

        return jsonify(course), 201

    @app.route("/courses/<course_id>", methods=["GET"])
    def get_course(course_id):
        courses = load_courses()
        course = next((item for item in courses if item["id"] == course_id), None)
        if course is None:
            return jsonify({"error": "Course not found"}), 404
        return jsonify(course), 200

    @app.route("/courses/<course_id>", methods=["PUT"])
    def update_course(course_id):
        payload = request.get_json(silent=True) or {}
        courses = load_courses()
        course = next((item for item in courses if item["id"] == course_id), None)

        if course is None:
            return jsonify({"error": "Course not found"}), 404

        for field in ["course_name", "description", "target_completion_date", "status"]:
            if field in payload:
                course[field] = payload[field]

        save_courses(courses)
        return jsonify(course), 200

    @app.route("/courses/<course_id>", methods=["DELETE"])
    def delete_course(course_id):
        courses = load_courses()
        course = next((item for item in courses if item["id"] == course_id), None)
        if course is None:
            return jsonify({"error": "Course not found"}), 404

        remaining_courses = [item for item in courses if item["id"] != course_id]
        save_courses(remaining_courses)
        return jsonify({"message": "Course deleted successfully"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
