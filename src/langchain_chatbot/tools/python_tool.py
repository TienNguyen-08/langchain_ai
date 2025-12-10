"""Python Tool - Execute Python code for data processing."""

from typing import Any, Dict, Optional
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
import json


class PythonToolInput(BaseModel):
    """Input schema for Python Tool."""
    code: str = Field(description="Python code to execute")
    variables: Optional[Dict[str, Any]] = Field(default=None, description="Input variables for the code")
    timeout: int = Field(default=30, description="Execution timeout in seconds")


class PythonTool(BaseTool):
    """Tool for executing Python code.
    
    Responsibilities:
    - Execute Python code for data processing
    - Process tables and Gantt charts
    """
    
    name: str = "python"
    description: str = "Execute Python code for data processing and analysis"
    args_schema: type[BaseModel] = PythonToolInput
    
    def __init__(self, safe_mode: bool = True, **kwargs):
        """Initialize Python Tool.
        
        Args:
            safe_mode: Enable safe execution mode (restrict dangerous operations)
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(**kwargs)
        self.safe_mode = safe_mode
    
    def _run(
        self,
        code: str,
        variables: Optional[Dict[str, Any]] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """Execute Python code.
        
        Args:
            code: Python code to execute
            variables: Input variables
            timeout: Execution timeout
            
        Returns:
            Execution result
        """
        # TODO: Implement safe Python execution
        # 1. Validate code (check for dangerous operations if safe_mode)
        # 2. Prepare execution environment
        # 3. Execute code with timeout
        # 4. Capture output and errors
        # 5. Return result
        
        if self.safe_mode:
            # Check for dangerous operations
            dangerous_keywords = ["import os", "import sys", "eval", "exec", "__import__"]
            if any(keyword in code for keyword in dangerous_keywords):
                return {
                    "error": "Dangerous operations detected in safe mode",
                    "success": False,
                }
        
        try:
            # Prepare execution environment
            exec_globals = {
                "__builtins__": __builtins__,
                "json": json,
            }
            if variables:
                exec_globals.update(variables)
            
            # Execute code
            exec_locals = {}
            exec(code, exec_globals, exec_locals)
            
            # Get result (look for 'result' variable or last expression)
            result = exec_locals.get("result", "Code executed successfully")
            
            return {
                "success": True,
                "result": result,
                "output": str(result),
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__,
            }
    
    async def _arun(
        self,
        code: str,
        variables: Optional[Dict[str, Any]] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """Execute Python code asynchronously.
        
        Args:
            code: Python code to execute
            variables: Input variables
            timeout: Execution timeout
            
        Returns:
            Execution result
        """
        return self._run(code, variables, timeout)
    
    def _validate_code(self, code: str) -> tuple[bool, Optional[str]]:
        """Validate Python code for safety.
        
        Args:
            code: Python code to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # TODO: Implement code validation
        # Check syntax, dangerous operations, etc.
        
        try:
            compile(code, "<string>", "exec")
            return True, None
        except SyntaxError as e:
            return False, f"Syntax error: {str(e)}"

