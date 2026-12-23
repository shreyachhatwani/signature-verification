
import os
import sqlite3
import uuid

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
from werkzeug.utils import secure_filename

from signature_verifier import verify_signature


app = Flask(__name__)
app.secret_key = "demo-secret-key-change-this"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STORAGE_DIR = os.path.join(
    BASE_DIR, "storage", "signatures"
)

DATABASE = os.path.join(
    BASE_DIR, "storage", "customers.db"
)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

MAX_FILE_SIZE = 5 * 1024 * 1024

os.makedirs(STORAGE_DIR, exist_ok=True)


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def save_signature(file):
    if not file or not file.filename:
        raise ValueError("Please select a signature image.")

    if not allowed_file(file.filename):
        raise ValueError("Only PNG, JPG and JPEG images are allowed.")

    filename = secure_filename(file.filename)

    extension = filename.rsplit(".", 1)[1].lower()

    unique_name = f"{uuid.uuid4().hex}.{extension}"

    save_path = os.path.join(
        STORAGE_DIR, unique_name
    )

    file.save(save_path)

    # Validate that OpenCV can read the uploaded image
    import cv2

    image = cv2.imread(save_path, cv2.IMREAD_GRAYSCALE)

    if image is None or image.size == 0:
        os.remove(save_path)
        raise ValueError("The uploaded file is not a valid image.")

    return unique_name


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS signatures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            filename TEXT NOT NULL,
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db()

    customers = conn.execute("""
        SELECT
            c.customer_id,
            c.customer_name,
            COUNT(s.id) AS signature_count
        FROM customers c
        LEFT JOIN signatures s
            ON c.customer_id = s.customer_id
        GROUP BY c.customer_id
        ORDER BY c.customer_name
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        customers=customers
    )


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        customer_id = request.form.get(
            "customer_id", ""
        ).strip().upper()

        customer_name = request.form.get(
            "customer_name", ""
        ).strip()

        files = request.files.getlist("signatures")

        files = [
            file for file in files
            if file and file.filename
        ]

        if not customer_id or not customer_name:
            flash("Please enter customer ID and name.")
            return redirect(url_for("register"))

        if not 1 <= len(files) <= 3:
            flash("Upload between 1 and 3 specimen signatures.")
            return redirect(url_for("register"))

        conn = get_db()

        existing = conn.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (customer_id,)
        ).fetchone()

        if existing:
            conn.close()
            flash("Customer ID already exists.")
            return redirect(url_for("register"))

        saved_files = []

        try:
            for file in files:
                saved_files.append(save_signature(file))

            conn.execute("""
                INSERT INTO customers (
                    customer_id, customer_name
                ) VALUES (?, ?)
            """, (customer_id, customer_name))

            for filename in saved_files:
                conn.execute("""
                    INSERT INTO signatures (
                        customer_id, filename
                    ) VALUES (?, ?)
                """, (customer_id, filename))

            conn.commit()

            flash("Customer registered successfully!")

        except Exception as error:
            conn.rollback()

            for filename in saved_files:
                path = os.path.join(STORAGE_DIR, filename)

                if os.path.exists(path):
                    os.remove(path)

            flash(str(error))

        finally:
            conn.close()

        return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/verify", methods=["GET", "POST"])
def verify():

    conn = get_db()

    customers = conn.execute("""
        SELECT customer_id, customer_name
        FROM customers
        ORDER BY customer_name
    """).fetchall()

    conn.close()

    result = None

    if request.method == "POST":

        customer_id = request.form.get(
            "customer_id", ""
        ).strip().upper()

        submitted_file = request.files.get(
            "submitted_signature"
        )

        conn = get_db()

        customer = conn.execute("""
            SELECT * FROM customers
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        references = conn.execute("""
            SELECT filename FROM signatures
            WHERE customer_id = ?
        """, (customer_id,)).fetchall()

        conn.close()

        if not customer:
            flash("Customer not found.")
            return redirect(url_for("verify"))

        if not references:
            flash("No registered signatures found.")
            return redirect(url_for("verify"))

        uploaded_name = None

        try:
            uploaded_name = save_signature(submitted_file)

            reference_paths = [
                os.path.join(STORAGE_DIR, row["filename"])
                for row in references
            ]

            submitted_path = os.path.join(
                STORAGE_DIR, uploaded_name
            )

            comparison = verify_signature(
                reference_paths,
                submitted_path
            )

            result = {
                "customer_name": customer["customer_name"],
                "customer_id": customer_id,
                "best_score": comparison["best_score"],
                "individual_scores": comparison["individual_scores"],
                "status": comparison["status"],
                "reference_count": len(references)
            }

        except Exception as error:
            flash(f"Verification error: {error}")

        finally:
            if uploaded_name:
                uploaded_path = os.path.join(
                    STORAGE_DIR, uploaded_name
                )

                if os.path.exists(uploaded_path):
                    os.remove(uploaded_path)

    return render_template(
        "verify.html",
        customers=customers,
        result=result
    )


if __name__ == "__main__":
    init_db()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
