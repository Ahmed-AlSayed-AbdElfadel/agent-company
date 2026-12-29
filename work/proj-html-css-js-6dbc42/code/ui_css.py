import os

def create_css_file(filename="style.css"):
    css_content = """
:root {
  --primary-color: #2563eb;
  --bg-color: #f8fafc;
  --text-color: #1e293b;
  --border-color: #cbd5e1;
}

body {
  font-family: system-ui, -apple-system, sans-serif;
  background-color: var(--bg-color);
  color: var(--text-color);
  margin: 0;
  padding: 20px;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
  background: #ffffff;
}

th, td {
  padding: 12px;
  border: 1px solid var(--border-color);
  text-align: left;
}

th {
  background-color: var(--primary-color);
  color: white;
}

form {
  background: #ffffff;
  padding: 20px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
}

input, select, button {
  display: block;
  width: 100%;
  padding: 10px;
  margin-bottom: 15px;
  border: 1px solid var(--border-color);
  border-radius: 4px;
}

button {
  background-color: var(--primary-color);
  color: white;
  border: none;
  cursor: pointer;
}

@media (max-width: 768px) {
  body {
    padding: 10px;
  }
  
  table, form {
    padding: 10px;
  }
}
"""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(css_content.strip())

if __name__ == "__main__":
    create_css_file()


import os
