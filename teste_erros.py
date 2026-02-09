import os
import subprocess
import logging
from flask import Flask, request, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Erro 1: ExposiÃ§Ã£o de dados sensÃ­veis
@app.route('/api/v1/show_password')
def show_password():
    password = os.getenv("APP_SECRET_PASSWORD", "default_password")  # Use environment variable for sensitive data
    return jsonify({"message": "Sensitive data access is prohibited."})

@app.route('/api/v1/run_command')
def run_command():
    # Erro 2: InjeÃ§Ã£o de comando
    command = request.args.get('command')
    allowed_commands = ["ls", "whoami", "pwd"]
    if command in allowed_commands:
        result = subprocess.check_output(command, shell=True, text=True)  # Safe command execution
        return result
    else:
        return jsonify({"error": "Invalid or unauthorized command"}), 400

@app.route('/api/v1/files')
def read_file_content():
    filepath = request.args.get('filepath')
    # Erro 3: Leitura de caminho de arquivo tratada inseguramente
    allowed_directory = '/safe_directory'
    full_path = os.path.abspath(filepath)
    if full_path.startswith(allowed_directory) and os.path.exists(full_path):
        with open(full_path, 'r') as file:
            content = file.read()
        return content
    else:
        return jsonify({"error": "Invalid file path or unauthorized access"}), 400

# Erro 5: Uso desnecessÃ¡rio de recursos em um loop
def accumulate_large_numbers():
    return sum(i for i in range(10000000))  # Use generator for memory efficiency

if __name__ == "__main__":
    app.run(debug=False)  # Disable debug mode for production deployment