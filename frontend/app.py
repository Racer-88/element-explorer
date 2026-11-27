import requests
from flask import Flask, redirect, render_template, request, url_for

from frontend import api_client

app = Flask(__name__)


@app.route("/")
def home():
    search = request.args.get("search", "")
    elements = api_client.get_elements(search)
    return render_template("index.html", elements=elements, search=search)


@app.route("/elements/<int:element_id>")
def details(element_id):
    element = api_client.get_element(element_id)
    return render_template("details.html", element=element)


def form_data():
    # HTML forms send strings. Pydantic converts and validates numeric fields.
    return {field: request.form.get(field, "").strip() for field in
            ("atomic_number", "name", "symbol", "atomic_mass", "category", "state", "notes")}


def error_message(error):
    response = error.response
    detail = response.json().get("detail", "Invalid input.")
    if isinstance(detail, list):
        return "; ".join(f"{item['loc'][-1]}: {item['msg']}" for item in detail)
    return detail


@app.route("/elements/new", methods=["GET", "POST"])
def create():
    data = {}
    if request.method == "POST":
        data = form_data()
        try:
            element = api_client.create_element(data)
        except requests.HTTPError as error:
            if error.response.status_code not in (409, 422):
                raise
            return render_template("form.html", heading="Add element", element=data,
                                   error=error_message(error)), error.response.status_code
        return redirect(url_for("details", element_id=element["id"]))
    return render_template("form.html", heading="Add element", element=data)


@app.route("/elements/<int:element_id>/edit", methods=["GET", "POST"])
def edit(element_id):
    if request.method == "POST":
        data = form_data()
        try:
            api_client.update_element(element_id, data)
        except requests.HTTPError as error:
            if error.response.status_code not in (409, 422):
                raise
            return render_template("form.html", heading="Edit element", element=data,
                                   error=error_message(error)), error.response.status_code
        return redirect(url_for("details", element_id=element_id))
    element = api_client.get_element(element_id)
    return render_template("form.html", heading="Edit element", element=element)


@app.route("/elements/<int:element_id>/delete", methods=["POST"])
def delete(element_id):
    # A browser form uses POST; the API client sends the actual HTTP DELETE.
    api_client.delete_element(element_id)
    return redirect(url_for("home"))


@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", heading="Not found", message="This page or element does not exist."), 404


@app.errorhandler(requests.RequestException)
def api_error(error):
    if isinstance(error, requests.HTTPError) and error.response.status_code == 404:
        return not_found(error)
    return render_template("error.html", heading="API unavailable",
                           message="Check that the FastAPI server is running on port 8000."), 503


if __name__ == "__main__":
    app.run(port=5000, debug=True)
