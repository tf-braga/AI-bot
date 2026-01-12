import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    try:
        absolute_dir = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_dir, directory)
        target_path = os.path.normpath(full_path) 
        valid_target_dir = os.path.commonpath([absolute_dir, target_path]) == absolute_dir
        
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_path):
            return f'Error: "{directory}" is not a directory'
        
        file_list = os.listdir(target_path)
        formatted_strings = []
        for file in file_list:
            file_name = os.path.join(target_path, file)
            valid_path = os.path.isdir(file_name)
            path_size = os.path.getsize(file_name)
            final_string = f"- {file}: file_size={path_size} bytes, is_dir={valid_path}"
            formatted_strings.append(final_string)
        return "\n".join(formatted_strings)
    except Exception as e:
        return f"Error: {e}"

