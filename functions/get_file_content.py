import os
import config
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the full text contents of a file at the given path.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file whose contents should be read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)

print(f"DEBUG: Value of config.MAX_CHARS is: {config.MAX_CHARS}")

def get_file_content(working_directory, file_path):
    try:
        absolute_dir = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_dir, file_path)
        target_path = os.path.normpath(full_path) 
        valid_target_dir = os.path.commonpath([absolute_dir, target_path]) == absolute_dir
            
        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_path, "r") as f:
            content = f.read(config.MAX_CHARS)

            if f.read(1):
                content += f'[...File "{file_path}" truncated at {config.MAX_CHARS} characters]'
        return content
    except Exception as e:
        return f"Error: {e}"
        