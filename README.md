# IT Help Desk Ticketing & Inventory API

A Python Flask REST API for managing IT support tickets, equipment inventory, device assignments, technician work, and user issue history.

This project models a small internal IT help desk system. Employees can have devices assigned to them, submit support tickets, and have their issue history tracked. Technicians can be assigned to tickets, update ticket statuses, and document troubleshooting steps through ticket notes.

## Project Overview

The goal of this project was to build a realistic backend API for an IT support environment. I wanted the project to reflect common help desk workflows, including:

* Tracking users and technicians
* Managing support tickets
* Assigning tickets to technicians
* Updating ticket status as issues are worked
* Adding troubleshooting notes to tickets
* Tracking company equipment inventory
* Assigning and returning devices
* Viewing a user's device and support history

This project was also built to practice backend development, relational database design, REST API structure, and API testing with Postman.

## Tech Stack

* Python
* Flask
* MySQL
* mysql-connector-python
* python-dotenv
* Flask-CORS
* Postman

## Features

### User Management

* Create users
* View all users
* View a single user by ID
* Filter users by role
* Track whether a user is an employee, technician, or admin

### Equipment Inventory

* Add equipment to inventory
* View all equipment
* View equipment by ID
* Filter equipment by status
* Update equipment records
* Track asset tags, device type, brand, model, serial number, purchase date, and status

### Device Assignments

* Assign available equipment to users
* Return assigned equipment
* Automatically update equipment status when assigned or returned
* View all device assignments
* View only active assignments

### Ticket Management

* Create support tickets
* View all tickets
* View a single ticket with troubleshooting notes
* Filter tickets by status, user, or technician
* Assign tickets to technicians
* Update ticket status
* Track ticket priority, category, creation date, update date, and resolution date

### Ticket Notes

* Add troubleshooting notes to tickets
* Track who wrote each note
* Support note types such as internal notes, customer updates, and troubleshooting notes

### User History

* View a user's ticket history
* View a user's device assignment history
* See previous issues and assigned equipment in one response

## Database Design

The project uses a MySQL database with five related tables:

| Table                | Description                                     |
| -------------------- | ----------------------------------------------- |
| `app_users`          | Stores employees, technicians, and admins       |
| `equipment`          | Stores company equipment and inventory records  |
| `device_assignments` | Tracks which users have which devices           |
| `tickets`            | Stores IT support tickets                       |
| `ticket_notes`       | Stores troubleshooting notes and ticket updates |

## Entity Relationships

* A user can have many tickets.
* A user can have many assigned devices.
* A ticket belongs to one requesting user.
* A ticket can be assigned to one technician.
* A ticket can have many notes.
* Equipment can be assigned to users through device assignments.

## Project Structure

```text
it-help-desk-api/
│
├── app.py
├── db.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
└── sql/
    ├── schema.sql
    └── seed.sql
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/it-help-desk-api.git
cd it-help-desk-api
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root.

You can copy the example file:

```bash
cp .env.example .env
```

Then update the values in `.env`:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=it_helpdesk
FLASK_ENV=development
```

Example local setup:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=helpdesk_user
DB_PASSWORD=helpdesk_password
DB_NAME=it_helpdesk
FLASK_ENV=development
```

The `.env` file should not be committed to GitHub.

## MySQL Setup

### 1. Start MySQL

If using Homebrew on macOS:

```bash
brew services start mysql
```

Check that MySQL is running:

```bash
brew services list | grep mysql
```

### 2. Log Into MySQL

```bash
mysql -u root -p
```

### 3. Create a Project User

Inside MySQL, run:

```sql
CREATE USER 'helpdesk_user'@'localhost' IDENTIFIED BY 'helpdesk_password';

GRANT ALL PRIVILEGES ON it_helpdesk.* TO 'helpdesk_user'@'localhost';

FLUSH PRIVILEGES;
```

If the database does not exist yet, you can create it before granting privileges:

```sql
CREATE DATABASE it_helpdesk;
```

Then exit MySQL:

```sql
exit;
```

### 4. Create and Seed the Database

From the project root, log into MySQL again:

```bash
mysql -u root -p
```

Then run:

```sql
SOURCE sql/schema.sql;
SOURCE sql/seed.sql;
```

Verify that the tables were created:

```sql
USE it_helpdesk;
SHOW TABLES;
```

You should see:

```text
app_users
device_assignments
equipment
ticket_notes
tickets
```

## Running the API

From the project root, make sure the virtual environment is active:

```bash
source .venv/bin/activate
```

Run the Flask app:

```bash
python app.py
```

The API will start at:

```text
http://127.0.0.1:5000
```

To confirm the API is running, visit:

```text
http://127.0.0.1:5000/health
```

Expected response:

```json
{
  "message": "IT Help Desk API is running",
  "status": "ok"
}
```

## API Endpoints

### Health

| Method | Endpoint  | Description                 |
| ------ | --------- | --------------------------- |
| GET    | `/health` | Confirms the API is running |

### Users

| Method | Endpoint                   | Description                            |
| ------ | -------------------------- | -------------------------------------- |
| GET    | `/users`                   | Get all users                          |
| GET    | `/users?role=technician`   | Get users filtered by role             |
| GET    | `/users/<user_id>`         | Get one user by ID                     |
| POST   | `/users`                   | Create a new user                      |
| GET    | `/users/<user_id>/history` | Get a user's ticket and device history |

### Equipment

| Method | Endpoint                      | Description                      |
| ------ | ----------------------------- | -------------------------------- |
| GET    | `/equipment`                  | Get all equipment                |
| GET    | `/equipment?status=available` | Get equipment filtered by status |
| GET    | `/equipment/<equipment_id>`   | Get one equipment item           |
| POST   | `/equipment`                  | Add a new equipment item         |
| PUT    | `/equipment/<equipment_id>`   | Update an equipment item         |

### Device Assignments

| Method | Endpoint                              | Description                 |
| ------ | ------------------------------------- | --------------------------- |
| GET    | `/assignments`                        | Get all device assignments  |
| GET    | `/assignments?active=true`            | Get only active assignments |
| POST   | `/assignments`                        | Assign a device to a user   |
| PATCH  | `/assignments/<assignment_id>/return` | Return an assigned device   |

### Tickets

| Method | Endpoint                      | Description                                   |
| ------ | ----------------------------- | --------------------------------------------- |
| GET    | `/tickets`                    | Get all tickets                               |
| GET    | `/tickets?status=open`        | Get tickets filtered by status                |
| GET    | `/tickets?user_id=1`          | Get tickets for a specific user               |
| GET    | `/tickets?technician_id=3`    | Get tickets assigned to a specific technician |
| GET    | `/tickets/<ticket_id>`        | Get one ticket with its notes                 |
| POST   | `/tickets`                    | Create a new ticket                           |
| PATCH  | `/tickets/<ticket_id>/assign` | Assign a ticket to a technician               |
| PATCH  | `/tickets/<ticket_id>/status` | Update ticket status                          |
| POST   | `/tickets/<ticket_id>/notes`  | Add a troubleshooting note to a ticket        |

## Example Requests

### Create a User

```http
POST /users
```

```json
{
  "first_name": "Alex",
  "last_name": "Morgan",
  "email": "alex.morgan@example.com",
  "department": "Finance",
  "role": "employee"
}
```

Example response:

```json
{
  "message": "User created successfully",
  "user_id": 6
}
```

### Add Equipment

```http
POST /equipment
```

```json
{
  "asset_tag": "LT-1003",
  "device_type": "Laptop",
  "brand": "Apple",
  "model": "MacBook Air M2",
  "serial_number": "SN-MBA-1003",
  "status": "available",
  "purchase_date": "2025-01-10"
}
```

Example response:

```json
{
  "message": "Equipment created successfully",
  "equipment_id": 6
}
```

### Assign Equipment to a User

```http
POST /assignments
```

```json
{
  "user_id": 6,
  "equipment_id": 6,
  "notes": "Assigned during new hire setup."
}
```

Example response:

```json
{
  "message": "Device assigned successfully",
  "assignment_id": 3
}
```

### Create a Ticket

```http
POST /tickets
```

```json
{
  "user_id": 6,
  "title": "Unable to access shared drive",
  "description": "User receives a permission denied error when opening the department shared drive.",
  "category": "network",
  "priority": "high"
}
```

Example response:

```json
{
  "message": "Ticket created successfully",
  "ticket_id": 4
}
```

### Assign a Ticket to a Technician

```http
PATCH /tickets/4/assign
```

```json
{
  "technician_id": 3
}
```

Example response:

```json
{
  "message": "Ticket assigned successfully"
}
```

### Add a Troubleshooting Note

```http
POST /tickets/4/notes
```

```json
{
  "author_id": 3,
  "note": "Confirmed the user can access other network resources. Issue appears limited to shared drive permissions.",
  "note_type": "troubleshooting"
}
```

Example response:

```json
{
  "message": "Ticket note added successfully",
  "note_id": 4
}
```

### Update Ticket Status

```http
PATCH /tickets/4/status
```

```json
{
  "status": "resolved"
}
```

Example response:

```json
{
  "message": "Ticket status updated successfully"
}
```

### View User History

```http
GET /users/6/history
```

Example response:

```json
{
  "user": {
    "id": 6,
    "first_name": "Alex",
    "last_name": "Morgan",
    "email": "alex.morgan@example.com",
    "department": "Finance",
    "role": "employee"
  },
  "tickets": [
    {
      "id": 4,
      "user_id": 6,
      "technician_id": 3,
      "title": "Unable to access shared drive",
      "description": "User receives a permission denied error when opening the department shared drive.",
      "category": "network",
      "priority": "high",
      "status": "resolved"
    }
  ],
  "device_assignments": [
    {
      "id": 3,
      "asset_tag": "LT-1003",
      "device_type": "Laptop",
      "brand": "Apple",
      "model": "MacBook Air M2",
      "serial_number": "SN-MBA-1003"
    }
  ]
}
```

## Ticket Status Values

Tickets can use the following statuses:

```text
open
in_progress
waiting_on_user
resolved
closed
```

## Ticket Priority Values

Tickets can use the following priorities:

```text
low
medium
high
critical
```

## Ticket Category Values

Tickets can use the following categories:

```text
hardware
software
network
account
other
```

## Equipment Status Values

Equipment can use the following statuses:

```text
available
assigned
repair
retired
```

## Postman Collection

This repository includes a Postman collection for testing the API.

The collection includes requests for:

- Health check
- Creating users
- Creating equipment
- Assigning equipment
- Creating tickets
- Assigning tickets to technicians
- Adding troubleshooting notes
- Updating ticket status
- Viewing user history
- Testing invalid requests

To use the collection:

1. Open Postman.
2. Import `postman/it-help-desk-api.postman_collection.json`.
3. Import `postman/it-help-desk-local.postman_environment.json`.
4. Select the local environment.
5. Start the Flask API locally.
6. Run the collection.


## Troubleshooting

### MySQL Access Denied Error

If you see:

```text
Access denied for user 'root'@'localhost'
```

Check that your `.env` file has the correct MySQL username and password.

You can test your credentials manually with:

```bash
mysql -u your_mysql_user -p
```

Then enter the same password listed in your `.env` file.

If that works, restart the Flask server:

```bash
python app.py
```

### MySQL Is Not Running

If the API cannot connect to MySQL, check whether the MySQL service is running:

```bash
brew services list | grep mysql
```

Start MySQL with:

```bash
brew services start mysql
```

### Database Does Not Exist

If you get an error saying the database does not exist, rerun the schema file:

```bash
mysql -u root -p
```

Then:

```sql
SOURCE sql/schema.sql;
SOURCE sql/seed.sql;
```

### Duplicate Email or Asset Tag Error

The database requires unique values for fields like:

* User email
* Equipment asset tag
* Equipment serial number

If you get a duplicate error, change the email, asset tag, or serial number in your request body.

## Future Improvements

Possible future improvements include:

* Add user authentication
* Add role-based access control
* Add pagination for large ticket lists
* Add ticket due dates or SLA tracking
* Add file attachments for screenshots or logs
* Add automated tests with pytest
* Add a frontend dashboard
* Add ticket search by keyword
* Add technician workload reporting
* Add equipment maintenance history

## What I Learned

This project helped me practice:

* Designing a relational MySQL database
* Creating REST API routes with Flask
* Connecting Python to MySQL
* Organizing backend logic around real support workflows
* Handling request validation and error responses
* Testing API behavior with Postman
* Writing setup documentation for a local development project

## Author

Abigail Yahn

Computer Science student at Oregon State University

GitHub: [yahna8](https://github.com/yahna8)
