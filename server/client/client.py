from flask import Flask, render_template, request
from client_class import ClientUtility

app = Flask(__name__)
client = ClientUtility("http://localhost:5500/client/template/upload")

@app.route("/", methods=["GET","POST"])
def index():
    response = ""
    if request.method == "POST":
        file=request.files.get("file")
        message=request.form.get("message")
        response= client.send_file(file, message)

    return render_template('index.html', response=response)

if __name__ == "__main__":
    app.run(port=8000, debug=True)    