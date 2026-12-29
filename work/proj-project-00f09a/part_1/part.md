```python
import os


def surgical_edit(file_path: str, new_content: str) -> None:
    """Applies surgical modification to a single specified file path.

    Ensures no other files in the system are opened, read, or written to.

    Args:
        file_path (str): The absolute or relative path to the target file.
        new_content (str): The content to write into the target file.

    Raises:
        FileNotFoundError: If the target file does not exist.
        ValueError: If the file_path is empty or invalid.
    """
    if not file_path or not isinstance(file_path, str):
        raise ValueError("Invalid file path provided.")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Target file not found: {file_path}")

    # Open and write strictly to the target file path only
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)
```

```python
import os
import tempfile
import unittest


class TestSurgicalEdit(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory and multiple test files
        self.test_dir = tempfile.TemporaryDirectory()

        self.target_file = os.path.join(self.test_dir.name, "target.txt")
        self.untouched_file_1 = os.path.join(self.test_dir.name, "other1.txt")
        self.untouched_file_2 = os.path.join(self.test_dir.name, "other2.txt")

        # Initialize files with initial content
        with open(self.target_file, "w", encoding="utf-8") as f:
            f.write("Initial Target Content")

        with open(self.untouched_file_1, "w", encoding="utf-8") as f:
            f.write("Untouched Content 1")

        with open(self.untouched_file_2, "w", encoding="utf-8") as f:
            f.write("Untouched Content 2")

    def tearDown(self):
        self.test_dir.cleanup()

    def test_surgical_edit_isolates_changes(self):
        # Record mtimes and content of untouched files before operation
        mtime1_before = os.path.getmtime(self.untouched_file_1)
        mtime2_before = os.path.getmtime(self.untouched_file_2)
        
        with open(self.untouched_file_1, "r", encoding="utf-8") as f:
            content1_before = f.read()
            
        with open(self.untouched_file_2, "r", encoding="utf-8") as f:
            content2_before = f.read()

        # Perform the surgical edit
        new_text = "Updated Target Content"
        surgical_edit(self.target_file, new_text)

        # Verify target file was updated
        with open(self.target_file, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), new_text)

        # Verify untouched files remain completely unchanged
        mtime1_after = os.path.getmtime(self.untouched_file_1)
        mtime2_after = os.path.getmtime(self.untouched_file_2)
        
        with open(self.untouched_file_1, "r", encoding="utf-8") as f:
            content1_after = f.read()
            
        with open(self.untouched_file_2, "r", encoding="utf-8") as f:
            content2_after = f.read()

        self.assertEqual(content1_before, content1_after)
        self.assertEqual(content2_before, content2_after)
        self.assertEqual(mtime1_before, mtime1_after)
        self.assertEqual(mtime2_before, mtime2_after)

    def test_surgical_edit_invalid_path(self):
        with self.assertRaises(ValueError):
            surgical_edit("", "Some content")

    def test_surgical_edit_file_not_found(self):
        missing_file = os.path.join(self.test_dir.name, "nonexistent.txt")
        with self.assertRaises(FileNotFoundError):
            surgical_edit(missing_file, "Some content")


if __name__ == "__main__":
    unittest.main()
```
