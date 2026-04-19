import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write contents in a specific file relative to the working directory, you will receive feedback about Returns a message indicating how many characters were written and whether the operation succeeded.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path to write content to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="content that will be written in the file",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    abs_path_dir = os.path.normpath(os.path.abspath(working_directory))
    abs_path_file = os.path.normpath(os.path.join(abs_path_dir, file_path))

    if os.path.commonpath([abs_path_dir, abs_path_file]) != abs_path_dir:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    
    if os.path.isdir(abs_path_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'
    
    try:
        os.makedirs(os.path.dirname(abs_path_file), exist_ok=True)
        with open(abs_path_file, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"