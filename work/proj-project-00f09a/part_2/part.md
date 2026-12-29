```python
import os
import hashlib
import time
import unittest
import tempfile
import shutil

class SurgicalEditor:
    @staticmethod
    def modify_file(file_path, target_content, new_content):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        updated_content = content.replace(target_content, new_content)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)

class TestSurgicalEditorIsolation(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        
        self.files_data = {
            "target.txt": "Line 1: Keep\nLine 2: Target\nLine 3: Keep",
            "other_1.txt": "Static content for file 1",
            "other_2.txt": "Static content for file 2",
            "other_3.txt": "Static content for file 3"
        }
        
        self.file_paths = {}
        self.initial_states = {}
        
        for filename, content in self.files_data.items():
            path = os.path.join(self.test_dir, filename)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            time.sleep(0.01) 
            
            self.file_paths[filename] = path
            self.initial_states[filename] = {
                "mtime": os.path.getmtime(path),
                "checksum": self._get_checksum(path),
                "content": content
            }

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _get_checksum(self, file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def test_surgical_modification_isolation(self):
        target_path = self.file_paths["target.txt"]
        
        SurgicalEditor.modify_file(target_path, "Line 2: Target", "Line 2: Modified")
        
        non_target_files = [f for f in self.file_paths.keys() if f != "target.txt"]
        
        report = []
        for filename in non_target_files:
            path = self.file_paths[filename]
            current_mtime = os.path.getmtime(path)
            current_checksum = self._get_checksum(path)
            
            initial_mtime = self.initial_states[filename]["mtime"]
            initial_checksum = self.initial_states[filename]["checksum"]
            
            self.assertEqual(initial_checksum, current_checksum, f"FAIL: Checksum mismatch for {filename}")
            self.assertEqual(initial_mtime, current_mtime, f"FAIL: Modification time changed for {filename}")
            
            report.append(f"[PASS] File '{filename}' remained untouched. Checksum and MTime verified.")

        print("\n--- Surgical Editor Isolation Report ---")
        for line in report:
            print(line)
        print("----------------------------------------\n")

if __name__ == '__main__':
    unittest.main()
```
