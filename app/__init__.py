"""Assignment Submission Portal (Flask)."""
import os

from flask import Flask, redirect, render_template, request, url_for, flash

from .storage import SubmissionStore
from .validation import validate_submission


def create_app(data_file: str = None) -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret")
    data_file = data_file or os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data", "submissions.json"
    )
    store = SubmissionStore(data_file)
    app.config["STORE"] = store

    @app.route("/", methods=["GET", "POST"])
    def index():
        errors, form = [], {}
        if request.method == "POST":
            form = request.form.to_dict()
            errors = validate_submission(form)
            if not errors:
                store.add(form)
                flash("Submission saved successfully.")
                return redirect(url_for("index"))
        return render_template("index.html", errors=errors, form=form,
                               submissions=store.all()), (400 if errors else 200)

    @app.route("/api/submissions", methods=["POST"])
    def api_submit():
        data = request.get_json(silent=True) or {}
        errors = validate_submission(data)
        if errors:
            return {"saved": False, "errors": errors}, 400
        return {"saved": True, "submission": store.add(data)}, 201

    @app.route("/api/submissions", methods=["GET"])
    def api_list():
        return {"submissions": store.all()}

    return app
