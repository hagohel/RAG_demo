import os

def write_code_to_md(file_path, md_file):
    with open(file_path, 'r') as f:
        code = f.read()
    md_file.write(f"```python:{file_path}\n")
    md_file.write(code)
    md_file.write("\n```\n\n")

def generate_markdown(project_root, output_md):
    with open(output_md, 'w') as md_file:
        for root, dirs, files in os.walk(project_root):
            # Write the directory structure
            relative_path = os.path.relpath(root, project_root)
            if relative_path != '.':
                md_file.write(f"- **{relative_path}**/\n")
            for file in files:
                if file.endswith('.py') or file == 'README.md':
                    md_file.write(f"  - {file}\n")
                    write_code_to_md(os.path.join(root, file), md_file)

if __name__ == "__main__":
    project_root = 'src'  # Change this to your project root
    output_md = 'project_structure.md'
    generate_markdown(project_root, output_md)