from crewai.tools import tool


@tool("Read File")
def read_file(file_path: str) -> str:
    """Read the contents of a file from the local filesystem.
    Use this when you need to read a file to analyze its contents.
    The file_path should be the full path to the file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File not found at {file_path}"
    except Exception as e:
        return f"Error reading file: {str(e)}"
