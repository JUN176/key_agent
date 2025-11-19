import os
import json
from typing import Optional, List


def read_datafile(
    file_name: str,
    start_line: Optional[int] = None,
    end_line: Optional[int] = None
) -> str:
    """
    读取 datafile 目录下指定文件的全部或部分内容。

    此工具用于读取存储在 datafile 目录中的数据文件，支持读取整个文件或指定行范围的内容。

    Args:
        file_name (str): datafile 目录下的文件名（例如: "example.txt"）。
        start_line (Optional[int]): 起始行号（从 1 开始，包含此行）。
            如果为 None，则从文件开头读取。
        end_line (Optional[int]): 结束行号（从 1 开始，包含此行）。
            如果为 None，则读取到文件末尾。

    Returns:
        str: 包含请求文件内容的字符串。如果发生错误（例如文件不存在、行号无效），
            则返回描述错误的字符串。
    """
    file_path = os.path.join("datafile", file_name)
    
    if not os.path.isfile(file_path):
        return f"Error: File not found or path is a directory: '{file_path}'"

    if start_line is not None and start_line <= 0:
        return f"Error: start_line must be a positive number, but got {start_line}."
    
    if end_line is not None and end_line <= 0:
        return f"Error: end_line must be a positive number, but got {end_line}."

    if start_line and end_line and start_line > end_line:
        return (f"Error: start_line ({start_line}) cannot be greater than "
                f"end_line ({end_line}).")

    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            if start_line is None and end_line is None:
                return f.read()

            lines = f.readlines()
            
            start_index = (start_line - 1) if start_line is not None else 0
            end_index = end_line if end_line is not None else len(lines)
            
            if start_index >= len(lines):
                return (f"Error: start_line ({start_line}) is beyond the end of "
                        f"the file (total lines: {len(lines)}).")
            
            requested_lines = lines[start_index:end_index]
            return "".join(requested_lines)

    except IOError as e:
        return f"Error: Could not read file '{file_path}'. Reason: {e}"


def write_file(file_name: str, content: str) -> str:
    """
    在项目根目录下创建或覆盖文件并写入内容。
    
    此工具用于在项目根目录下写入任何格式的文件。如果文件不存在，会自动创建新文件；
    如果文件已存在，则会覆盖原有内容。支持写入文本文件、代码文件等各种格式。
    
    Args:
        file_name (str): 要创建或写入的文件名（例如: "output.txt", "script.py", "data.json"）。
            文件会被创建在项目根目录下。
        content (str): 要写入文件的内容。
    
    Returns:
        str: 成功时返回成功消息（包含文件的绝对路径），失败时返回错误消息。
    """
    if not file_name or file_name.strip() == "":
        return "Error: file_name cannot be empty."
    
    if os.path.sep in file_name or '/' in file_name or '\\' in file_name:
        return f"Error: file_name should not contain path separators. Use simple file name only. Got: '{file_name}'"
    
    file_path = os.path.abspath(file_name)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote content to {file_path}"
    except Exception as e:
        return f"Error writing to file {file_path}: {e}"


def read_json_file(file_name: str) -> str:
    """
    读取项目根目录下的 JSON 文件内容。
    
    此工具用于读取项目根目录中的 JSON 文件，并返回其内容的字符串表示。
    适用于读取配置文件、示例数据等 JSON 格式的文件。
    
    Args:
        file_name (str): 根目录下的 JSON 文件名（例如: "example.json", "config.json"）。
    
    Returns:
        str: 成功时返回 JSON 文件的内容（格式化的字符串），失败时返回错误消息。
    """
    if not file_name or file_name.strip() == "":
        return "Error: file_name cannot be empty."
    
    if os.path.sep in file_name or '/' in file_name or '\\' in file_name:
        return f"Error: file_name should not contain path separators. Use simple file name only. Got: '{file_name}'"
    
    file_path = os.path.abspath(file_name)
    
    if not os.path.isfile(file_path):
        return f"Error: File not found: '{file_path}'"
    
    if not file_name.lower().endswith('.json'):
        return f"Error: File must have .json extension. Got: '{file_name}'"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
            return json.dumps(json_data, ensure_ascii=False, indent=2)
    except json.JSONDecodeError as e:
        return f"Error: Invalid JSON format in file '{file_path}'. Reason: {e}"
    except IOError as e:
        return f"Error: Could not read file '{file_path}'. Reason: {e}"


def list_datafiles() -> str:
    """
    列出 datafile 目录下所有文件的名称。
    
    此工具用于获取 datafile 目录中所有文件的列表，帮助 Agent 了解有哪些文件需要分析。
    返回文件名列表的 JSON 字符串格式。
    
    Returns:
        str: 成功时返回包含所有文件名的 JSON 数组字符串，失败时返回错误消息。
    """
    datafile_dir = "datafile"
    
    if not os.path.isdir(datafile_dir):
        return f"Error: Directory not found: '{datafile_dir}'"
    
    try:
        files = [f for f in os.listdir(datafile_dir) 
                if os.path.isfile(os.path.join(datafile_dir, f))]
        
        files.sort()
        
        result = {
            "total_files": len(files),
            "files": files[:1200000] if len(files) > 100 else files,
            "note": f"Showing first 100 of {len(files)} files" if len(files) > 1200000 else "All files listed"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error: Could not list files in '{datafile_dir}'. Reason: {e}"


def read_batch_files(file_names: List[str]) -> str:
    """
    批量读取 datafile 目录下多个文件的内容，并组织成结构化格式。
    
    此工具用于一次性读取多个文件（建议每批30个），返回包含所有文件内容的结构化字符串。
    每个文件内容带有明确的文件标识，便于后续处理时对应到原始文件。
    
    Args:
        file_names (List[str]): datafile 目录下的文件名列表（例如: ["file1.txt", "file2.txt"]）。
    
    Returns:
        str: 包含所有文件内容的结构化字符串。格式如下：
            ==========FILE_START: filename1.txt==========
            文件内容...
            ==========FILE_END: filename1.txt==========
            
            ==========FILE_START: filename2.txt==========
            文件内容...
            ==========FILE_END: filename2.txt==========
    """
    if not file_names:
        return "Error: file_names list is empty."
    
    result_parts = []
    datafile_dir = "datafile"
    
    for file_name in file_names:
        file_path = os.path.join(datafile_dir, file_name)
        
        if not os.path.isfile(file_path):
            result_parts.append(f"==========FILE_START: {file_name}==========\n")
            result_parts.append(f"Error: File not found: '{file_path}'\n")
            result_parts.append(f"==========FILE_END: {file_name}==========\n\n")
            continue
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            result_parts.append(f"==========FILE_START: {file_name}==========\n")
            result_parts.append(content)
            if not content.endswith('\n'):
                result_parts.append('\n')
            result_parts.append(f"==========FILE_END: {file_name}==========\n\n")
        except IOError as e:
            result_parts.append(f"==========FILE_START: {file_name}==========\n")
            result_parts.append(f"Error: Could not read file '{file_path}'. Reason: {e}\n")
            result_parts.append(f"==========FILE_END: {file_name}==========\n\n")
    
    return "".join(result_parts)
