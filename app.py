from flask import Flask, render_template, request
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# MySQL Database Connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME"),
        port=int(os.environ.get("DB_PORT", 3306))
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():

    day_order = request.form.get("day_order")
    hour = request.form.get("hour")

    try:
        day_order = int(day_order)
        hour = int(hour)

        if day_order not in range(1, 7) or hour not in range(1, 6):
            return "Invalid Day Order or Period", 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                f.faculty_id,
                f.faculty_name,
                f.department
            FROM faculty f
            WHERE NOT EXISTS (
                SELECT 1
                FROM timetable t
                WHERE t.faculty_id = f.faculty_id
                AND t.day_order = %s
                AND t.hour_no = %s
            )
            ORDER BY f.faculty_name
        """

        cursor.execute(query, (day_order, hour))

        available_faculty = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "results.html",
            day_order=day_order,
            hour=hour,
            available_faculty=available_faculty
        )

    except mysql.connector.Error as error:
        return f"Database Error: {error}", 500

    except ValueError:
        return "Please select a valid Day Order and Period.", 400


if __name__ == "__main__":
    app.run(debug=True)