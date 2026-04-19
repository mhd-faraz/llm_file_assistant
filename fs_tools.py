"""
fs_tools.py - File System Tools for Resume Processing
"""

import os
import json
from datetime import datetime


def read_file(filepath: str) -> dict:
    """Read resume files (TXT, PDF, DOCX) and return content + metadata."""
    try:
        if not os.path.exists(filepath):
            return {"success": False, "error": f"File not found: {filepath}"}

        ext = os.path.splitext(filepath)[1].lower()
        content = ""

        if ext == ".txt":
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

        elif ext == ".pdf":
            import fitz  # PyMuPDF
            doc = fitz.open(filepath)
            for page in doc:
                content += page.get_text()
            doc.close()

        elif ext == ".docx":
            from docx import Document
            doc = Document(filepath)
            content = "\n".join([para.text for para in doc.paragraphs])

        else:
            return {"success": False, "error": f"Unsupported file type: {ext}"}

        stat = os.stat(filepath)
        return {
            "success": True,
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "extension": ext,
            "content": content,
            "size_bytes": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def list_files(directory: str, extension: str = None) -> list:
    """List all files in a directory, optionally filtered by extension."""
    try:
        if not os.path.exists(directory):
            return [{"error": f"Directory not found: {directory}"}]

        files = []
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            if not os.path.isfile(filepath):
                continue
            if extension and not filename.lower().endswith(extension.lower()):
                continue

            stat = os.stat(filepath)
            files.append({
                "filename": filename,
                "filepath": filepath,
                "extension": os.path.splitext(filename)[1].lower(),
                "size_bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            })

        return files

    except Exception as e:
        return [{"error": str(e)}]


def write_file(filepath: str, content: str) -> dict:
    """Write content to a file, creating directories if needed."""
    try:
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "success": True,
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "size_bytes": os.path.getsize(filepath),
            "message": f"File written successfully: {filepath}"
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def search_in_file(filepath: str, keyword: str) -> dict:
    """Search for a keyword in a file and return matches with context."""
    try:
        result = read_file(filepath)
        if not result["success"]:
            return result

        content = result["content"]
        lines = content.split("\n")
        matches = []

        for i, line in enumerate(lines):
            if keyword.lower() in line.lower():
                context_start = max(0, i - 1)
                context_end = min(len(lines), i + 2)
                matches.append({
                    "line_number": i + 1,
                    "line": line.strip(),
                    "context": "\n".join(lines[context_start:context_end]).strip()
                })

        return {
            "success": True,
            "filepath": filepath,
            "keyword": keyword,
            "total_matches": len(matches),
            "matches": matches
        }

    except Exception as e:
        return {"success": False, "error": str(e)}