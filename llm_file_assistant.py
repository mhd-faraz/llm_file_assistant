"""
llm_file_assistant.py - LLM Resume Assistant using Groq (JSON approach)
"""

import os
import json
import requests
from dotenv import load_dotenv
from fs_tools import read_file, list_files, write_file, search_in_file

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a resume file assistant. When the user asks something, respond with ONLY a JSON object (no extra text) in this format:

{"tool": "tool_name", "args": {...}}

Available tools:
1. list_files - List files in a directory
   args: {"directory": "path", "extension": ".txt"} (extension optional)

2. read_file - Read a file's content
   args: {"filepath": "path/to/file"}

3. search_in_file - Search keyword in a file
   args: {"filepath": "path/to/file", "keyword": "word"}

4. write_file - Write content to a file
   args: {"filepath": "path/to/file", "content": "text"}

5. answer - Answer directly without a tool
   args: {"response": "your answer"}

IMPORTANT: For multi-step tasks like 'read and write summary', do ONE tool at a time. Start with read_file first.

Examples:
User: "list files in resumes folder"
{"tool": "list_files", "args": {"directory": "resumes"}}

User: "read resume_faraz.txt"
{"tool": "read_file", "args": {"filepath": "resumes/resume_faraz.txt"}}

User: "find Python in resume_faraz.txt"
{"tool": "search_in_file", "args": {"filepath": "resumes/resume_faraz.txt", "keyword": "Python"}}

User: "read resume and write summary"
{"tool": "read_file", "args": {"filepath": "resumes/resume_faraz.txt"}}
"""


def call_tool(tool_name: str, args: dict) -> str:
    print(f"\n🔧 Tool: {tool_name} | Args: {args}")
    if tool_name == "read_file":
        return json.dumps(read_file(**args))
    elif tool_name == "list_files":
        return json.dumps(list_files(**args))
    elif tool_name == "write_file":
        return json.dumps(write_file(**args))
    elif tool_name == "search_in_file":
        return json.dumps(search_in_file(**args))
    return json.dumps({"error": f"Unknown tool: {tool_name}"})


def ask_groq(user_query: str, depth: int = 0):
    if depth > 3:
        return

    if depth == 0:
        print(f"\n👤 User: {user_query}")
        print("─" * 50)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query}
        ],
        "temperature": 0
    }

    response = requests.post(GROQ_URL, headers=headers, json=payload)
    data = response.json()

    if "error" in data:
        print(f"❌ API Error: {data['error']['message']}")
        return

    raw = data["choices"][0]["message"]["content"].strip()

    # Clean markdown if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        parsed = json.loads(raw)
        tool = parsed.get("tool")
        args = parsed.get("args", {})

        if tool == "answer":
            print(f"\n🤖 Assistant: {args.get('response', '')}")
            return

        # Call the tool
        tool_result = call_tool(tool, args)
        result_data = json.loads(tool_result)

        # If read_file was called and original query mentions writing/summary
        write_keywords = ["write", "summary", "save", "create", "output"]
        if tool == "read_file" and any(w in user_query.lower() for w in write_keywords):
            content = result_data.get("content", "")
            filepath = args.get("filepath", "unknown")
            name = os.path.basename(filepath).replace(".txt", "")

            # Ask LLM to generate summary
            summary_payload = {
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": "You are a resume assistant. Generate a clean, concise summary of the given resume content."},
                    {"role": "user", "content": f"Write a professional summary for this resume:\n\n{content}"}
                ]
            }
            summary_resp = requests.post(GROQ_URL, headers=headers, json=summary_payload)
            summary_text = summary_resp.json()["choices"][0]["message"]["content"]

            # Determine output filepath
            if "output/" in user_query:
                import re
                match = re.search(r'output/\S+', user_query)
                out_path = match.group() if match else f"output/summary_{name}.txt"
            else:
                out_path = f"output/summary_{name}.txt"

            # Write the summary file
            write_result = call_tool("write_file", {
                "filepath": out_path,
                "content": summary_text
            })
            print(f"\n🤖 Assistant: Summary created and saved to '{out_path}' ✅")
            print(f"\n📄 Summary Preview:\n{summary_text[:300]}...")
            return

        # Otherwise just summarize the result
        summary_payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful resume assistant. Summarize tool results clearly and concisely."},
                {"role": "user", "content": user_query},
                {"role": "assistant", "content": f"Tool result: {tool_result}"},
                {"role": "user", "content": "Please summarize this result in a friendly way."}
            ]
        }
        summary_response = requests.post(GROQ_URL, headers=headers, json=summary_payload)
        summary_data = summary_response.json()
        final = summary_data["choices"][0]["message"]["content"]
        print(f"\n🤖 Assistant: {final}")

    except json.JSONDecodeError:
        print(f"\n🤖 Assistant: {raw}")


def main():
    print("=" * 50)
    print("   📄 LLM Resume File Assistant (Groq)")
    print("=" * 50)
    print("Type your query or 'quit' to exit\n")

    while True:
        query = input("You: ").strip()
        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not query:
            continue
        ask_groq(query)
        print()


if __name__ == "__main__":
    main()