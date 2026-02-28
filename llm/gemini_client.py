"""
Google Gemini Client Wrapper - Using new google.genai SDK
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
from google import genai  # New import method
from google.genai import types  # Type definitions


class GeminiClient:
    """Google Gemini Client Wrapper Class (using new SDK)"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize client
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")
        
        # Use new client initialization method
        self.client = genai.Client(api_key=self.api_key)
        
        # Set models
        self.default_model = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
        self.cheap_model = os.getenv("GEMINI_MODEL_CHEAP", "gemini-1.5-flash")
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Any:
        """
        Send chat completion request
        
        Args:
            messages: List of messages [{"role": "system/user", "content": "..."}]
            tools: Tool definitions
            model: Model name
            temperature: Temperature parameter
            max_tokens: Maximum tokens
        
        Returns:
            OpenAI-compatible response format
        """
        model_name = model or self.default_model
        
        # Convert message format
        system_prompt = ""
        user_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                user_messages.append(msg["content"])
        
        # Build complete prompt
        full_prompt = f"{system_prompt}\n\n{' '.join(user_messages)}"
        
        # Add tools to prompt if available
        if tools:
            full_prompt += f"\n\nAvailable tools: {json.dumps(tools, ensure_ascii=False, indent=2)}"
            full_prompt += "\nPlease return tool calls in JSON format: {\"tool\": \"tool_name\", \"parameters\": {...}}"
        
        # Configure generation parameters
        config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens or 2048,
        }
        
        # Call new SDK
        response = self.client.models.generate_content(
            model=model_name,
            contents=full_prompt,
            config=config
        )
        
        # Convert to compatible format
        return self._convert_response(response, tools)
    
    def _convert_response(self, gemini_response, tools=None):
        """
        Convert Gemini response to compatible format
        """
        class MockResponse:
            def __init__(self, content, tool_calls=None):
                self.choices = [MockChoice(content, tool_calls)]
        
        class MockChoice:
            def __init__(self, content, tool_calls=None):
                self.message = MockMessage(content, tool_calls)
        
        class MockMessage:
            def __init__(self, content, tool_calls=None):
                self.content = content
                self.tool_calls = tool_calls
        
        class MockToolCall:
            def __init__(self, name, arguments):
                self.function = MockFunction(name, arguments)
        
        class MockFunction:
            def __init__(self, name, arguments):
                self.name = name
                self.arguments = arguments
        
        content = gemini_response.text
        
        # Attempt to parse JSON format tool calls
        tool_calls = None
        if tools and content and "{" in content and "}" in content:
            try:
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    tool_data = json.loads(json_match.group())
                    if "tool" in tool_data and "parameters" in tool_data:
                        tool_calls = [MockToolCall(
                            tool_data["tool"],
                            json.dumps(tool_data["parameters"])
                        )]
                        content = content.replace(json_match.group(), "").strip()
            except:
                pass
        
        return MockResponse(content, tool_calls)
    
    def parse_function_call(self, response) -> Optional[Dict]:
        """
        Parse function call
        """
        if (hasattr(response.choices[0].message, 'tool_calls') and 
            response.choices[0].message.tool_calls):
            tool_call = response.choices[0].message.tool_calls[0]
            return {
                "name": tool_call.function.name,
                "arguments": json.loads(tool_call.function.arguments)
            }
        return None


# Global client singleton
_gemini_client = None

def get_gemini_client() -> GeminiClient:
    """Get Gemini client singleton"""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client

gemini_client = get_gemini_client()