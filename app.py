from datetime import date, datetime

from flask import Flask, jsonify, request
from flask_cors import CORS
from mysql.connector import Error

from db import get_connection

app = Flask(__name__)
CORS(app)


def serialize_row(row):
    """
    Converts MySQL rows into JSON-safe dictionaries.
    MySQL dates and timestamps are not automatically JSON serializable,
    so this converts them into strings.
    """
    if row is None:
        return None

    serialized = {}

    for key, value in row.items():
        if isinstance(value, (datetime, date)):
            serialized[key] = value.isoformat()
        else:
            serialized[key] = value

    return serialized


def error_response(message, status_code=400):
    """
    Helper function for returning consistent error responses.
    """
    return jsonify({"error": message}), status_code


@app.route("/health", methods=["GET"])
def health_check():
    """
    Simple route to confirm the API is running.
    """
    return jsonify({"status": "ok", "message": "IT Help Desk API is running"}), 200


# ---------------------------------------------------------
# USERS ROUTES
# ---------------------------------------------------------

@app.route("/users", methods=["GET"])
def get_users():
    """
    Returns all users.
    Optional query parameter:
    /users?role=technician
    """
    role = request.args.get("role")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if role:
            cursor.execute(
                "SELECT * FROM app_users WHERE role = %s ORDER BY id",
                (role,)
            )
        else:
            cursor.execute("SELECT * FROM app_users ORDER BY id")

        users = cursor.fetchall()
        users = [serialize_row(user) for user in users]

        return jsonify(users), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """
    Returns a single user by ID.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM app_users WHERE id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            return error_response("User not found", 404)

        return jsonify(serialize_row(user)), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/users", methods=["POST"])
def create_user():
    """
    Creates a new user.
    Required JSON fields:
    - first_name
    - last_name
    - email

    Optional:
    - department
    - role
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    required_fields = ["first_name", "last_name", "email"]

    for field in required_fields:
        if field not in data or not data[field]:
            return error_response(f"Missing required field: {field}")

    first_name = data["first_name"]
    last_name = data["last_name"]
    email = data["email"]
    department = data.get("department")
    role = data.get("role", "employee")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            INSERT INTO app_users (first_name, last_name, email, department, role)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (first_name, last_name, email, department, role)
        )

        connection.commit()
        new_user_id = cursor.lastrowid

        return jsonify({
            "message": "User created successfully",
            "user_id": new_user_id
        }), 201

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


# ---------------------------------------------------------
# EQUIPMENT ROUTES
# ---------------------------------------------------------

@app.route("/equipment", methods=["GET"])
def get_equipment():
    """
    Returns all equipment.
    Optional query parameter:
    /equipment?status=available
    """
    status = request.args.get("status")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if status:
            cursor.execute(
                "SELECT * FROM equipment WHERE status = %s ORDER BY id",
                (status,)
            )
        else:
            cursor.execute("SELECT * FROM equipment ORDER BY id")

        equipment = cursor.fetchall()
        equipment = [serialize_row(item) for item in equipment]

        return jsonify(equipment), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/equipment/<int:equipment_id>", methods=["GET"])
def get_single_equipment(equipment_id):
    """
    Returns one equipment item by ID.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM equipment WHERE id = %s", (equipment_id,))
        item = cursor.fetchone()

        if not item:
            return error_response("Equipment item not found", 404)

        return jsonify(serialize_row(item)), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/equipment", methods=["POST"])
def create_equipment():
    """
    Creates a new equipment item.
    Required:
    - asset_tag
    - device_type

    Optional:
    - brand
    - model
    - serial_number
    - status
    - purchase_date
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    required_fields = ["asset_tag", "device_type"]

    for field in required_fields:
        if field not in data or not data[field]:
            return error_response(f"Missing required field: {field}")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            INSERT INTO equipment
            (asset_tag, device_type, brand, model, serial_number, status, purchase_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                data["asset_tag"],
                data["device_type"],
                data.get("brand"),
                data.get("model"),
                data.get("serial_number"),
                data.get("status", "available"),
                data.get("purchase_date"),
            )
        )

        connection.commit()
        new_equipment_id = cursor.lastrowid

        return jsonify({
            "message": "Equipment created successfully",
            "equipment_id": new_equipment_id
        }), 201

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


@app.route("/equipment/<int:equipment_id>", methods=["PUT"])
def update_equipment(equipment_id):
    """
    Updates an equipment item.
    This uses PUT, so the request can include any fields that need updating.
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    allowed_fields = [
        "asset_tag",
        "device_type",
        "brand",
        "model",
        "serial_number",
        "status",
        "purchase_date",
    ]

    fields_to_update = []
    values = []

    for field in allowed_fields:
        if field in data:
            fields_to_update.append(f"{field} = %s")
            values.append(data[field])

    if not fields_to_update:
        return error_response("No valid fields provided for update")

    values.append(equipment_id)

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        update_query = f"""
            UPDATE equipment
            SET {", ".join(fields_to_update)}
            WHERE id = %s
        """

        cursor.execute(update_query, tuple(values))
        connection.commit()

        if cursor.rowcount == 0:
            return error_response("Equipment item not found", 404)

        return jsonify({"message": "Equipment updated successfully"}), 200

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


# ---------------------------------------------------------
# DEVICE ASSIGNMENT ROUTES
# ---------------------------------------------------------

@app.route("/assignments", methods=["GET"])
def get_assignments():
    """
    Returns all device assignments with user and equipment details.
    Optional:
    /assignments?active=true
    """
    active = request.args.get("active")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                da.id,
                da.user_id,
                da.equipment_id,
                da.assigned_at,
                da.returned_at,
                da.notes,
                CONCAT(u.first_name, ' ', u.last_name) AS assigned_to,
                e.asset_tag,
                e.device_type,
                e.brand,
                e.model
            FROM device_assignments da
            JOIN app_users u ON da.user_id = u.id
            JOIN equipment e ON da.equipment_id = e.id
        """

        if active == "true":
            query += " WHERE da.returned_at IS NULL"

        query += " ORDER BY da.id"

        cursor.execute(query)
        assignments = cursor.fetchall()
        assignments = [serialize_row(assignment) for assignment in assignments]

        return jsonify(assignments), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/assignments", methods=["POST"])
def create_assignment():
    """
    Assigns a device to a user.

    Required:
    - user_id
    - equipment_id

    Optional:
    - notes
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    required_fields = ["user_id", "equipment_id"]

    for field in required_fields:
        if field not in data:
            return error_response(f"Missing required field: {field}")

    user_id = data["user_id"]
    equipment_id = data["equipment_id"]
    notes = data.get("notes")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM app_users WHERE id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            return error_response("User not found", 404)

        cursor.execute("SELECT * FROM equipment WHERE id = %s", (equipment_id,))
        equipment = cursor.fetchone()

        if not equipment:
            return error_response("Equipment item not found", 404)

        if equipment["status"] != "available":
            return error_response("Equipment is not available for assignment", 400)

        cursor.execute(
            """
            INSERT INTO device_assignments (user_id, equipment_id, notes)
            VALUES (%s, %s, %s)
            """,
            (user_id, equipment_id, notes)
        )

        cursor.execute(
            """
            UPDATE equipment
            SET status = 'assigned'
            WHERE id = %s
            """,
            (equipment_id,)
        )

        connection.commit()
        new_assignment_id = cursor.lastrowid

        return jsonify({
            "message": "Device assigned successfully",
            "assignment_id": new_assignment_id
        }), 201

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


@app.route("/assignments/<int:assignment_id>/return", methods=["PATCH"])
def return_assignment(assignment_id):
    """
    Marks an assigned device as returned.
    This updates the assignment and changes the equipment status back to available.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM device_assignments
            WHERE id = %s
            """,
            (assignment_id,)
        )

        assignment = cursor.fetchone()

        if not assignment:
            return error_response("Assignment not found", 404)

        if assignment["returned_at"] is not None:
            return error_response("Device has already been returned", 400)

        equipment_id = assignment["equipment_id"]

        cursor.execute(
            """
            UPDATE device_assignments
            SET returned_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            (assignment_id,)
        )

        cursor.execute(
            """
            UPDATE equipment
            SET status = 'available'
            WHERE id = %s
            """,
            (equipment_id,)
        )

        connection.commit()

        return jsonify({"message": "Device returned successfully"}), 200

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


# ---------------------------------------------------------
# TICKET ROUTES
# ---------------------------------------------------------

@app.route("/tickets", methods=["GET"])
def get_tickets():
    """
    Returns all tickets.
    Optional filters:
    /tickets?status=open
    /tickets?user_id=1
    /tickets?technician_id=3
    """
    status = request.args.get("status")
    user_id = request.args.get("user_id")
    technician_id = request.args.get("technician_id")

    query = """
        SELECT
            t.id,
            t.user_id,
            t.technician_id,
            t.title,
            t.description,
            t.category,
            t.priority,
            t.status,
            t.created_at,
            t.updated_at,
            t.resolved_at,
            CONCAT(requester.first_name, ' ', requester.last_name) AS requester_name,
            CONCAT(tech.first_name, ' ', tech.last_name) AS technician_name
        FROM tickets t
        JOIN app_users requester ON t.user_id = requester.id
        LEFT JOIN app_users tech ON t.technician_id = tech.id
    """

    filters = []
    values = []

    if status:
        filters.append("t.status = %s")
        values.append(status)

    if user_id:
        filters.append("t.user_id = %s")
        values.append(user_id)

    if technician_id:
        filters.append("t.technician_id = %s")
        values.append(technician_id)

    if filters:
        query += " WHERE " + " AND ".join(filters)

    query += " ORDER BY t.created_at DESC"

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, tuple(values))
        tickets = cursor.fetchall()
        tickets = [serialize_row(ticket) for ticket in tickets]

        return jsonify(tickets), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    """
    Returns one ticket by ID, including all notes.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                t.id,
                t.user_id,
                t.technician_id,
                t.title,
                t.description,
                t.category,
                t.priority,
                t.status,
                t.created_at,
                t.updated_at,
                t.resolved_at,
                CONCAT(requester.first_name, ' ', requester.last_name) AS requester_name,
                CONCAT(tech.first_name, ' ', tech.last_name) AS technician_name
            FROM tickets t
            JOIN app_users requester ON t.user_id = requester.id
            LEFT JOIN app_users tech ON t.technician_id = tech.id
            WHERE t.id = %s
            """,
            (ticket_id,)
        )

        ticket = cursor.fetchone()

        if not ticket:
            return error_response("Ticket not found", 404)

        cursor.execute(
            """
            SELECT
                tn.id,
                tn.ticket_id,
                tn.author_id,
                tn.note,
                tn.note_type,
                tn.created_at,
                CONCAT(u.first_name, ' ', u.last_name) AS author_name
            FROM ticket_notes tn
            JOIN app_users u ON tn.author_id = u.id
            WHERE tn.ticket_id = %s
            ORDER BY tn.created_at
            """,
            (ticket_id,)
        )

        notes = cursor.fetchall()

        ticket = serialize_row(ticket)
        ticket["notes"] = [serialize_row(note) for note in notes]

        return jsonify(ticket), 200

    finally:
        cursor.close()
        connection.close()


@app.route("/tickets", methods=["POST"])
def create_ticket():
    """
    Creates a new ticket.

    Required:
    - user_id
    - title
    - description

    Optional:
    - category
    - priority
    - technician_id
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    required_fields = ["user_id", "title", "description"]

    for field in required_fields:
        if field not in data or not data[field]:
            return error_response(f"Missing required field: {field}")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM app_users WHERE id = %s",
            (data["user_id"],)
        )

        requester = cursor.fetchone()

        if not requester:
            return error_response("Requester user not found", 404)

        technician_id = data.get("technician_id")

        if technician_id:
            cursor.execute(
                "SELECT * FROM app_users WHERE id = %s AND role IN ('technician', 'admin')",
                (technician_id,)
            )

            technician = cursor.fetchone()

            if not technician:
                return error_response("Technician not found or user is not a technician/admin", 400)

        cursor.execute(
            """
            INSERT INTO tickets
            (user_id, technician_id, title, description, category, priority, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'open')
            """,
            (
                data["user_id"],
                technician_id,
                data["title"],
                data["description"],
                data.get("category", "other"),
                data.get("priority", "medium"),
            )
        )

        connection.commit()
        new_ticket_id = cursor.lastrowid

        return jsonify({
            "message": "Ticket created successfully",
            "ticket_id": new_ticket_id
        }), 201

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


@app.route("/tickets/<int:ticket_id>/status", methods=["PATCH"])
def update_ticket_status(ticket_id):
    """
    Updates the status of a ticket.

    Required:
    - status

    Valid statuses:
    open, in_progress, waiting_on_user, resolved, closed
    """
    data = request.get_json()

    if not data or "status" not in data:
        return error_response("Missing required field: status")

    new_status = data["status"]

    valid_statuses = ["open", "in_progress", "waiting_on_user", "resolved", "closed"]

    if new_status not in valid_statuses:
        return error_response("Invalid ticket status")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM tickets WHERE id = %s", (ticket_id,))
        ticket = cursor.fetchone()

        if not ticket:
            return error_response("Ticket not found", 404)

        if new_status in ["resolved", "closed"]:
            cursor.execute(
                """
                UPDATE tickets
                SET status = %s, resolved_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (new_status, ticket_id)
            )
        else:
            cursor.execute(
                """
                UPDATE tickets
                SET status = %s, resolved_at = NULL
                WHERE id = %s
                """,
                (new_status, ticket_id)
            )

        connection.commit()

        return jsonify({"message": "Ticket status updated successfully"}), 200

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


@app.route("/tickets/<int:ticket_id>/assign", methods=["PATCH"])
def assign_ticket(ticket_id):
    """
    Assigns a ticket to a technician.

    Required:
    - technician_id
    """
    data = request.get_json()

    if not data or "technician_id" not in data:
        return error_response("Missing required field: technician_id")

    technician_id = data["technician_id"]

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM tickets WHERE id = %s", (ticket_id,))
        ticket = cursor.fetchone()

        if not ticket:
            return error_response("Ticket not found", 404)

        cursor.execute(
            """
            SELECT *
            FROM app_users
            WHERE id = %s AND role IN ('technician', 'admin')
            """,
            (technician_id,)
        )

        technician = cursor.fetchone()

        if not technician:
            return error_response("Technician not found or user is not a technician/admin", 400)

        cursor.execute(
            """
            UPDATE tickets
            SET technician_id = %s, status = 'in_progress'
            WHERE id = %s
            """,
            (technician_id, ticket_id)
        )

        connection.commit()

        return jsonify({"message": "Ticket assigned successfully"}), 200

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


@app.route("/tickets/<int:ticket_id>/notes", methods=["POST"])
def add_ticket_note(ticket_id):
    """
    Adds a troubleshooting note to a ticket.

    Required:
    - author_id
    - note

    Optional:
    - note_type
    """
    data = request.get_json()

    if not data:
        return error_response("Request body must be JSON")

    required_fields = ["author_id", "note"]

    for field in required_fields:
        if field not in data or not data[field]:
            return error_response(f"Missing required field: {field}")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM tickets WHERE id = %s", (ticket_id,))
        ticket = cursor.fetchone()

        if not ticket:
            return error_response("Ticket not found", 404)

        cursor.execute("SELECT * FROM app_users WHERE id = %s", (data["author_id"],))
        author = cursor.fetchone()

        if not author:
            return error_response("Author not found", 404)

        cursor.execute(
            """
            INSERT INTO ticket_notes (ticket_id, author_id, note, note_type)
            VALUES (%s, %s, %s, %s)
            """,
            (
                ticket_id,
                data["author_id"],
                data["note"],
                data.get("note_type", "troubleshooting"),
            )
        )

        connection.commit()
        new_note_id = cursor.lastrowid

        return jsonify({
            "message": "Ticket note added successfully",
            "note_id": new_note_id
        }), 201

    except Error as error:
        connection.rollback()
        return error_response(str(error), 500)

    finally:
        cursor.close()
        connection.close()


# ---------------------------------------------------------
# USER HISTORY ROUTE
# ---------------------------------------------------------

@app.route("/users/<int:user_id>/history", methods=["GET"])
def get_user_history(user_id):
    """
    Returns a user's ticket history and device assignment history.
    This is useful for showing repeated issues or previous assigned equipment.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM app_users WHERE id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            return error_response("User not found", 404)

        cursor.execute(
            """
            SELECT *
            FROM tickets
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        tickets = cursor.fetchall()

        cursor.execute(
            """
            SELECT
                da.id,
                da.assigned_at,
                da.returned_at,
                da.notes,
                e.asset_tag,
                e.device_type,
                e.brand,
                e.model,
                e.serial_number
            FROM device_assignments da
            JOIN equipment e ON da.equipment_id = e.id
            WHERE da.user_id = %s
            ORDER BY da.assigned_at DESC
            """,
            (user_id,)
        )

        assignments = cursor.fetchall()

        return jsonify({
            "user": serialize_row(user),
            "tickets": [serialize_row(ticket) for ticket in tickets],
            "device_assignments": [serialize_row(assignment) for assignment in assignments]
        }), 200

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    app.run(debug=True)