call .venv/Scripts/Activate.bat
pip install openapi-python-client
openapi-python-client generate --url http://localhost:8000/openapi.json --output-path generated --overwrite
pause