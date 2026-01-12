import os
from langchain_core.tools import tool

@tool
def create_directory(path: str):
    """Creates a directory at the specified path."""
    os.makedirs(path, exist_ok=True)
    return f"Directory {path} created."

@tool
def write_file(path: str, content: str):
    """Writes content to a file at the specified path."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    return f"File {path} written successfully."

@tool
def list_files(path: str):
    """Lists files in the specified directory."""
    try:
        files = os.listdir(path)
        return "\n".join(files)
    except Exception as e:
        return str(e)

@tool
def scaffold_react_app(project_name: str):
    """Scaffolds a basic React application structure."""
    base_path = project_name
    files = {
        "package.json": '{"name": "' + project_name + '", "version": "0.1.0", "dependencies": {"react": "^18.0.0", "react-dom": "^18.0.0"}}',
        "src/App.js": 'import React from "react";\n\nfunction App() {\n  return <div>Hello React!</div>;\n}\n\nexport default App;',
        "src/index.js": 'import React from "react";\nimport ReactDOM from "react-dom/client";\nimport App from "./App";\n\nconst root = ReactDOM.createRoot(document.getElementById("root"));\nroot.render(<App />);',
        "public/index.html": '<!DOCTYPE html><html><head><title>React App</title></head><body><div id="root"></div></body></html>'
    }
    
    for rel_path, content in files.items():
        full_path = os.path.join(base_path, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(content)
            
    return f"React app '{project_name}' scaffolded with {len(files)} files."

@tool
def scaffold_python_app(project_name: str):
    """Scaffolds a basic Python application structure."""
    base_path = project_name
    files = {
        "main.py": 'def main():\n    print("Hello from ' + project_name + '!")\n\nif __name__ == "__main__":\n    main()',
        "requirements.txt": "requests\npytest",
        "README.md": f"# {project_name}\nA simple Python project.",
        "tests/test_main.py": "def test_answer():\n    assert True"
    }
    
    for rel_path, content in files.items():
        full_path = os.path.join(base_path, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(content)
            
    return f"Python app '{project_name}' scaffolded with {len(files)} files."
