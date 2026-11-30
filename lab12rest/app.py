
from flask import Flask, request, jsonify
import csv
import os

app = Flask(__name__)
employees = {}
next_id = 1


# Load 50 employees from CSV
def load_employees():
    global next_id

    csv_path = os.path.join(
        os.path.dirname(__file__), "employees.csv"
    )

    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            employee_id = int(row["id"])

            employees[employee_id] = {
                "id": employee_id,
                "firstName": row["firstName"],
                "lastName": row["lastName"],
                "role": row["role"]
            }

            next_id = max(next_id, employee_id + 1)


# Display all employees
@app.route("/employees", methods=["GET"])
def get_employees():
    return jsonify(list(employees.values()))


# Display one employee
@app.route("/employees/<int:id>", methods=["GET"])
def get_employee(id):
    if id not in employees:
        return jsonify({"error": "Employee not found"}), 404

    return jsonify(employees[id])


# Create a new employee
@app.route("/employees", methods=["POST"])
def create_employee():
    global next_id

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not all(
        isinstance(data.get(key), str) and data[key].strip()
        for key in ("firstName", "lastName", "role")
    ):
        return jsonify({"error": "Valid firstName, lastName and role required"}), 400

    employee = {
        "id": next_id,
        "firstName": data["firstName"],
        "lastName": data["lastName"],
        "role": data["role"]
    }

    employees[next_id] = employee
    next_id += 1

    return jsonify(employee), 201


# Update an employee
@app.route("/employees/<int:id>", methods=["PUT"])
def update_employee(id):
    if id not in employees:
        return jsonify({"error": "Employee not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    for key in ("firstName", "lastName", "role"):
        if key in data:
            if not isinstance(data[key], str) or not data[key].strip():
                return jsonify({"error": f"Invalid {key}"}), 400
            employees[id][key] = data[key]

    return jsonify(employees[id])


# Delete an employee
@app.route("/employees/<int:id>", methods=["DELETE"])
def delete_employee(id):
    if id not in employees:
        return jsonify({"error": "Employee not found"}), 404

    del employees[id]

    return jsonify({"message": "Employee deleted successfully"})


if __name__ == "__main__":
    load_employees()
    print(f"Loaded {len(employees)} employees")
    app.run(debug=True, port=5000)
