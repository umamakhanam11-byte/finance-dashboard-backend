from flask import Flask, jsonify, request
from models import db, User, FinancialRecord
from datetime import datetime
from functools import wraps

# --------------------------
# Role-based access decorator
# --------------------------
def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            data = request.get_json() or {}
            username = data.get("username") or request.args.get("username")
            
            if not username:
                return jsonify({"error": "Username required"}), 400

            user = User.query.filter_by(username=username).first()
            if not user:
                return jsonify({"error": "User not found"}), 404

            if not user.is_active:
                return jsonify({"error": "User is inactive"}), 403

            if user.role not in allowed_roles:
                return jsonify({"error": "Permission denied"}), 403

            return f(user, *args, **kwargs)
        return wrapper
    return decorator

# --------------------------
# App setup
# --------------------------
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# --------------------------
# Home
# --------------------------
@app.route("/")
def home():
    return jsonify({"message": "Finance Backend is running"})

# --------------------------
# User registration & login
# --------------------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    role = data.get("role")

    if not username or not password or not role:
        return jsonify({"error": "All fields are required"}), 400
    if role not in ["admin", "analyst", "viewer"]:
        return jsonify({"error": "Invalid role"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 400

    user = User(username=username, password=password, role=role)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User created successfully"}), 201

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user.password != password:
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({"message": "Login successful"}), 200

# --------------------------
# Records CRUD
# --------------------------
@app.route("/records", methods=["POST"])
@role_required("admin")  # Only admin can create
def create_record(user):
    data = request.get_json()
    amount = data.get("amount")
    record_type = data.get("type")
    category = data.get("category")
    date_str = data.get("date")
    notes = data.get("notes")

    if not all([amount, record_type, category, date_str]):
        return jsonify({"error": "Missing required fields"}), 400
    if record_type not in ["income", "expense"]:
        return jsonify({"error": "Type must be income or expense"}), 400

    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    record = FinancialRecord(
        user_id=user.id,
        amount=amount,
        type=record_type,
        category=category,
        date=date_obj,
        notes=notes
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({"message": "Record created successfully", "record": record.to_dict()}), 201

@app.route("/records", methods=["GET"])
@role_required("admin", "analyst", "viewer")
def get_records(user):
    query = FinancialRecord.query.filter_by(user_id=user.id)

    # Optional filters
    record_type = request.args.get("type")
    category = request.args.get("category")
    date_str = request.args.get("date")

    if record_type:
        query = query.filter_by(type=record_type)

    if category:
        query = query.filter_by(category=category)

    if date_str:
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            query = query.filter_by(date=date_obj)
        except:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    records = query.all()

    return jsonify({"records": [r.to_dict() for r in records]}), 200

@app.route("/records/<int:record_id>", methods=["PUT"])
@role_required("admin")  # Only admin can update
def update_record(user, record_id):
    data = request.get_json()
    record = FinancialRecord.query.get(record_id)
    if not record:
        return jsonify({"error": "Record not found"}), 404
    if record.user_id != user.id:
        return jsonify({"error": "Cannot edit another user’s record"}), 403

    record.amount = data.get("amount") or record.amount
    record.category = data.get("category") or record.category
    record.notes = data.get("notes") or record.notes

    db.session.commit()
    return jsonify({"message": "Record updated successfully", "record": record.to_dict()}), 200

@app.route("/records/<int:record_id>", methods=["DELETE"])
@role_required("admin")  # Only admin can delete
def delete_record(user, record_id):
    record = FinancialRecord.query.get(record_id)
    if not record:
        return jsonify({"error": "Record not found"}), 404
    if record.user_id != user.id:
        return jsonify({"error": "Cannot delete another user’s record"}), 403

    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": "Record deleted successfully"}), 200

# --------------------------
# Dashboard summary
# --------------------------
@app.route("/dashboard", methods=["GET"])
@role_required("admin", "analyst", "viewer")
def dashboard(user):
    records = FinancialRecord.query.filter_by(user_id=user.id).all()

    total_income = sum(r.amount for r in records if r.type == "income")
    total_expense = sum(r.amount for r in records if r.type == "expense")
    net_balance = total_income - total_expense

    # Expense category totals
    category_totals = {}
    for r in records:
        if r.type == "expense":
            category_totals[r.category] = category_totals.get(r.category, 0) + r.amount

    # Recent activity (sorted properly)
    recent_records = sorted(records, key=lambda r: r.date, reverse=True)[:5]
    recent_activity = [r.to_dict() for r in recent_records]

    # Monthly trends
    monthly_trends = {}
    for r in records:
        month_key = r.date.strftime("%Y-%m")
        if month_key not in monthly_trends:
            monthly_trends[month_key] = {"income": 0, "expense": 0}
        monthly_trends[month_key][r.type] += r.amount

    return jsonify({
        "total_income": total_income,
        "total_expense": total_expense,
        "net_balance": net_balance,
        "category_expense_totals": category_totals,
        "recent_activity": recent_activity,
        "monthly_trends": monthly_trends
    }), 200
# --------------------------
# Reset all financial records (for testing/cleanup)
# --------------------------
@app.route("/reset-records", methods=["POST"])
@role_required("admin")  # Only admin can do this
def reset_records(user):
    num_deleted = FinancialRecord.query.delete()
    db.session.commit()
    return jsonify({"message": f"Deleted {num_deleted} records. Ready for new clean data."}), 200
# --------------------------
# Populate clean financial records for testing
# --------------------------
@app.route("/populate-records", methods=["POST"])
@role_required("admin")  # Only admin can do this
def populate_records(user):
    from datetime import datetime

    # Sample records for each user
    sample_data = [
        {"type": "income", "category": "Salary", "amount": 5000, "notes": "Monthly salary"},
        {"type": "expense", "category": "Food", "amount": 200, "notes": "Groceries"},
        {"type": "expense", "category": "Entertainment", "amount": 150, "notes": "Movies"},
        {"type": "income", "category": "Freelance", "amount": 800, "notes": "Side project"},
        {"type": "expense", "category": "Transport", "amount": 100, "notes": "Bus pass"}
    ]

    users = User.query.all()  # Get all users
    FinancialRecord.query.delete()  # Clear existing records just in case

    # Add sample records for each user
    for u in users:
        for record in sample_data:
            fr = FinancialRecord(
                user_id=u.id,
                amount=record["amount"],
                type=record["type"],
                category=record["category"],
                date=datetime.now().date(),
                notes=record["notes"]
            )
            db.session.add(fr)

    db.session.commit()
    return jsonify({"message": f"Created {len(users)*len(sample_data)} financial records for testing."}), 201
# --------------------------
# Run app
# --------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
