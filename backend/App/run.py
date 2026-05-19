import os
import sys
import uvicorn

# Cette ligne force Python à savoir exactement où il se trouve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # On lance directement l'instance 'app' qui est dans main.py
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)