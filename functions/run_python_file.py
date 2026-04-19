import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="You can run/execute a python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path of python file that you can run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="arguments that you can include to the python file, None if there is no args"
                ),
                description="list of arguments that you can include to the python file, None if there is no args"
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    abs_path_dir = os.path.normpath(os.path.abspath(working_directory))
    abs_path_file = os.path.normpath(os.path.join(abs_path_dir, file_path))

    if os.path.commonpath([abs_path_dir, abs_path_file]) != abs_path_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(abs_path_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", abs_path_file]
    if args != None:
        command.extend(args)

    try:
        ret = subprocess.run(command, cwd=working_directory, text=True, timeout=30, capture_output=True)

        output = []
        
        out = ret.stdout
        err = ret.stderr

        if ret.returncode != 0:
            output.append(f"Process exited with code {ret.returncode}")
        
        if not out and not err:
            output.append("No output produced")
            output.append("No output produced")
        else:
            if out:
                output.append("STDOUT:" + out)
            if err:
                output.append("STDERR:" + err)
        return "\n".join(output)
    except Exception as e:
        return f"Error: executing Python file: {e}"