
import ast
import os

def find_imports(root_dir):
    for root, dirs, files in os.walk(root_dir):
        if 'venv' in root or '.git' in root or 'node_modules' in root:
            continue
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        tree = ast.parse(f.read())
                    
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                if alias.name == 'app' or alias.name.startswith('app.'):
                                    print(f"file: {path} -> imports: {alias.name}")
                        elif isinstance(node, ast.ImportFrom):
                            if node.module and (node.module == 'app' or node.module.startswith('app.')):
                                print(f"file: {path} -> from {node.module} import ...")
                except Exception as e:
                    pass

if __name__ == "__main__":
    find_imports('.')
