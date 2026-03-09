import os
import threading
import time
import random   
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
from flask_cors import CORS

UPLOAD_FOLDER = "uploads"
FILE_LIFETIME = 300

file_registry = {}

class ServerUtility:
    def run(self):
        self.app = Flask(__name__)
        CORS(self.app)

        self.app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        self.routes()

        print("Server running successfully on http://127.0.0.1:5001")
        self.app.run(
            host="0.0.0.0",
            port=5001,
            debug=True
        )

    def delete_file_after_delay(self, file_path):
        time.sleep(FILE_LIFETIME)
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Auto deleted: {file_path}")

    def routes(self):

        @self.app.route("/", methods=["GET"])
        def home():
            return "Server Running Successfully"

        @self.app.route("/upload", methods=["POST"])
        def upload_file():
            file = request.files.get("file")

            if not file:
                return jsonify({
                    "status": "error",
                    "msg": "No files uploaded"
                }), 400

            # otp is to generated atleast 6 digit!!
            file_id = str(random.randint(100000, 999999))

            # Avoid the same time-stamp or collison !!
            while any(f.startswith(file_id) for f in os.listdir(UPLOAD_FOLDER)):
                file_id = str(random.randint(100000, 999999))

            filename = file_id + "_" + secure_filename(file.filename)
            file_path = os.path.join(self.app.config['UPLOAD_FOLDER'], filename)

            file.save(file_path)

            threading.Thread(
                target=self.delete_file_after_delay,
                args=(file_path,),
                daemon=True
            ).start()

            # ✅ FIXED download URL
            download_url = f"http://127.0.0.1:5001/download/{file_id}"

            return jsonify({
                "message": "File uploaded successfully",
                "file_id": file_id,
                "download_url": download_url,
                "expires_in": "5 minutes"
            })

        @self.app.route("/download/<file_id>", methods=["GET"])
        def download_file(file_id):
            for file in os.listdir(UPLOAD_FOLDER):
                if file.startswith(file_id):
                    return send_file(
                        os.path.join(UPLOAD_FOLDER, file),
                        as_attachment=True
                    )
            return jsonify({"error": "File expired or not found"}), 404


if __name__ == "__main__":
    ServerUtility().run()
