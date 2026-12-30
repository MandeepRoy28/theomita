import difflib
from theomita.workspace import Workspace
from theomita.tools import ToolRegistry

def check_python(source: str) -> str | None:
    """Return an error message if syntax is None else None if valid syntax"""
    try:
        compile(source, "<source>", "exec")
        return None
    except (SyntaxError, ValueError) as e:
        return f"{type(e).__name__}: {e}"

# Language name -> function it checks
SYNTAX_CHECKERS = {
    "python" : check_python
}

def is_supported(language: str) -> bool:
    return language.lower() in SYNTAX_CHECKERS

def check_syntax(source: str, language: str) -> str | None:
    """Check source code using the checker for it's language"""

    if not is_supported(language):
        raise ValueError(f"Unsupported langugae: {language}")

    checker = SYNTAX_CHECKERS[language.lower()]
    return checker(source)

def validate_code(workspace: Workspace, path: str, language: str) -> str:

    file_path = workspace.resolve(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File Not Found: {path}")

    if not is_supported(language):
        return f"langugae not supported {language}"

    source = file_path.read_text(encoding="utf-8")
    error = check_syntax(source, language)

    if error is None:
        return f"Validation passed: {path}"

    return f"Validation failed: {error}"

def generate_fix(llm, source_code: str, language: str, error: str, feedback: str) -> str:
    """Ask the model for one corrected version of the code."""

    repair_prompt = f"""
        You are a code repair assistant.
        
        Programming language: {language}

        Your task is to fix the syntax errors in the provided source code.

        Original code:
        {source_code}

        Validation errors:
        {error}
        {feedback}
        Instructions:
        1. Preserve the original functionality
        2. Change only what is necessaru to fix the errors.
        3. Return the COMPLETE corrected source code.
        4. Do not include explanations.
        5. Do not include Markdown code fences.
    """
    prompt = llm.tokenizer.apply_chat_template(
                [{"role": "user", "content": repair_prompt}],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
    raw_response = llm.generate(
        prompt=prompt, max_tokens=2048
    )

    # Remove reasoning content
    if "</think>" in raw_response:
        corrected_code = raw_response.split("</think>", 1)[1].strip()
    else:
        corrected_code = raw_response.strip()

    # Remove Markdown code fences if present
    if corrected_code.startswith("```"):
        corrected_code = corrected_code.split("\n", 1)[1]

    if corrected_code.endswith("```"):
        corrected_code = corrected_code[:-3].strip()

    return corrected_code

def apply_fix(registry: ToolRegistry, path: str, language: str, source_code: str, corrected_code: str) -> str:
    """Show the change, ask for approval, save it, and check the saved file"""

    new_content = corrected_code + "\n"

    # 1. Show the change 
    diff = difflib.unified_diff(
        source_code.splitlines(),
        corrected_code.splitlines(),
        fromfile=f"{path} (current)",
        tofile=f"{path} (proposed)",
        lineterm=""
    )
    print("\n---Proposed Changes----")
    print("\n".join(diff))

    # 2. Write the change
    write_result = registry.execute(
        "write_file",
        path=path,
        content=new_content
    )

    # 3. Read the file back to see what change happned
    saved_code = registry.execute(
        "read_file",
        path=path
    )

    if saved_code != new_content:
        return f"{path} was not repaired. {write_result}"

    # 4. Validate the saved file
    error = check_syntax(saved_code, language)

    if error:
        return f"{path} was saved but still has an error: {error}"

    return f"Repaired {path}. The saved file passed validation"

def repair_code(llm, registry: ToolRegistry, path: str, language: str = "python"):

    # Stop if we don't have checker for this langugae
    if not is_supported(language):
        return f"Cannot repair {path}: {language} is not supported"

    # 1. Read the source code 
    source_code = registry.execute(
        "read_file",
        path=path
    )

    # 2. Validae teh source code
    error = check_syntax(source_code, language)

    # 3. Stop if validation succeeds
    if error is None:
        return "No syntax errors found. Repair not required"

    print("\n---Validation Failed---")
    print(error)

    # 4. Try for repair learn from each attempt
    max_attempts = 3
    feedback = ""

    for attempt in range(1, max_attempts + 1):
        print(f"\n---Attempt {attempt} of {max_attempts}")

        corrected_code = generate_fix(llm, source_code, language, error, feedback)
        print(corrected_code)

        # 5. Check the correction before trusting it
        if corrected_code:
            new_error = check_syntax(corrected_code, language)
        else:
            new_error = "The response was empty"

        if new_error is None:
            return apply_fix(registry, path, language, source_code, corrected_code)

        print("\n---Correction Rejected----")
        print(new_error)

        # 6. Tell the model what went wrong
        feedback = f"""
            Your previous attempt was: 
            {corrected_code}

            It failed with 
            {new_error}
        """

    return f"Could not repair {path} after {max_attempts} attempts. File not changed."

