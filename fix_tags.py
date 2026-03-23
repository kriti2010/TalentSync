import os
import re

def fix_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Regex to find {{ followed by any number of spaces/newlines and then the rest of the tag
    # and join them.
    # We look for {{ and split it if it has a newline before }}
    new_content = re.sub(r'\{\{\s*\n\s*', '{{ ', content)
    new_content = re.sub(r'\n\s*\}\}', ' }}', new_content)
    
    if content != new_content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Fixed {path}")

def main():
    base_dir = r"c:\Users\kriti\OneDrive\Desktop\django_project\talentsync\templates"
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.html'):
                fix_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
