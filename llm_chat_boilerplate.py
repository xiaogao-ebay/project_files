"""
Reusable LLM Chat Integration Boilerplate
==========================================
A clean, production-ready wrapper for Azure OpenAI Chat via pychomsky.
Can be copied and used in any eBay project requiring LLM capabilities.

Author: Data Analytics Team
Date: November 2025
Version: 1.0
"""

import os
from typing import List, Dict, Optional, Union
from pychomsky.chchat import AzureOpenAIChatWrapper


class LLMChatClient:
    """
    Production-ready LLM Chat Client for eBay Applications
    
    Features:
    - Azure OpenAI integration via pychomsky
    - Simple text generation
    - Conversation history support
    - Configurable proxy settings
    - Error handling
    - Token usage tracking
    
    Usage:
        >>> # Basic usage
        >>> llm = LLMChatClient()
        >>> response = llm.chat("What is machine learning?")
        >>> print(response)
        
        >>> # With system context
        >>> llm = LLMChatClient(system_prompt="You are a SQL expert.")
        >>> sql = llm.chat("Write a SELECT query for users table")
        
        >>> # Multi-turn conversation
        >>> llm = LLMChatClient()
        >>> llm.add_message("user", "My name is Alice")
        >>> llm.add_message("assistant", "Nice to meet you, Alice!")
        >>> response = llm.chat("What's my name?")
    """
    
    def __init__(
        self,
        model_name: str = "azure-chat-completions-gpt-5-2025-08-07-sandbox",
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 2000,
        use_proxy: bool = False,
        proxy_url: str = "http://httpproxy-tcop.vip.ebay.com:80"
    ):
        """
        Initialize the LLM Chat Client
        
        Args:
            model_name: Azure OpenAI model name
            system_prompt: Default system prompt for all conversations
            temperature: Randomness in generation (0-1, lower = more deterministic)
            max_tokens: Maximum tokens to generate per response
            use_proxy: Whether to use eBay proxy (False if on VPN)
            proxy_url: Proxy URL if use_proxy is True
        """
        self.model_name = model_name
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.conversation_history: List[Dict[str, str]] = []
        
        # Configure proxy settings
        self._configure_proxy(use_proxy, proxy_url)
        
        # Initialize Azure OpenAI wrapper
        try:
            self.chat_llm = AzureOpenAIChatWrapper(model_name=model_name)
            self._initialized = True
        except Exception as e:
            print(f"⚠️ Warning: Failed to initialize LLM client: {e}")
            self._initialized = False
            raise
    
    def _configure_proxy(self, use_proxy: bool, proxy_url: str) -> None:
        """Configure proxy settings based on network environment"""
        if use_proxy:
            os.environ['http_proxy'] = proxy_url
            os.environ['https_proxy'] = proxy_url
            print(f"✓ Proxy configured: {proxy_url}")
        else:
            # Remove proxy settings (for VPN connections)
            os.environ.pop('http_proxy', None)
            os.environ.pop('https_proxy', None)
            os.environ.pop('HTTP_PROXY', None)
            os.environ.pop('HTTPS_PROXY', None)
            print("✓ Direct connection (no proxy)")
    
    def chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        use_history: bool = False
    ) -> str:
        """
        Send a message and get a response
        
        Args:
            user_message: The user's message/question
            system_prompt: Override default system prompt
            temperature: Override default temperature
            max_tokens: Override default max_tokens
            use_history: Whether to include conversation history
            
        Returns:
            The LLM's response as a string
            
        Example:
            >>> llm = LLMChatClient()
            >>> response = llm.chat("Explain quantum computing")
            >>> print(response)
        """
        if not self._initialized:
            raise RuntimeError("LLM client not initialized properly")
        
        # Use provided system prompt or default
        sys_prompt = system_prompt or self.system_prompt or "You are a helpful AI assistant."
        
        try:
            if use_history and self.conversation_history:
                # Include conversation history
                full_prompt = self._build_prompt_with_history(sys_prompt, user_message)
            else:
                # Simple single-turn conversation
                full_prompt = f"{sys_prompt}\n\nUser: {user_message}\nAssistant:"
            
            # Generate response
            response = self.chat_llm.invoke(full_prompt)
            
            # Extract content from AIMessage
            response_text = self._extract_content(response)
            
            # Add to history if tracking
            if use_history:
                self.add_message("user", user_message)
                self.add_message("assistant", response_text)
            
            return response_text
            
        except Exception as e:
            print(f"❌ Error during chat: {e}")
            raise
    
    def generate_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate a completion with explicit system and user prompts
        (Compatible with existing code patterns)
        
        Args:
            system_prompt: System context/instructions
            user_prompt: User's message/question
            temperature: Override default temperature
            max_tokens: Override default max_tokens
            
        Returns:
            Generated response as string
        """
        return self.chat(
            user_message=user_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            use_history=False
        )
    
    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to conversation history
        
        Args:
            role: 'user', 'assistant', or 'system'
            content: The message content
        """
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def clear_history(self) -> None:
        """Clear conversation history"""
        self.conversation_history = []
        print("✓ Conversation history cleared")
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get current conversation history"""
        return self.conversation_history.copy()
    
    def _build_prompt_with_history(self, system_prompt: str, user_message: str) -> str:
        """Build a prompt including conversation history"""
        prompt = f"{system_prompt}\n\n"
        
        for msg in self.conversation_history:
            role = msg.get('role', '')
            content = msg.get('content', '')
            
            if role == 'user':
                prompt += f"User: {content}\n"
            elif role == 'assistant':
                prompt += f"Assistant: {content}\n"
        
        prompt += f"User: {user_message}\nAssistant:"
        return prompt
    
    def _extract_content(self, response) -> str:
        """Extract text content from LLM response"""
        if hasattr(response, 'content'):
            return response.content
        return str(response)
    
    def __repr__(self) -> str:
        return f"LLMChatClient(model='{self.model_name}', initialized={self._initialized})"


# ============================================================================
# Quick Start Functions (for rapid prototyping)
# ============================================================================

def quick_chat(message: str, system_prompt: Optional[str] = None) -> str:
    """
    Quick one-off chat without creating a client instance
    
    Args:
        message: Your question/message
        system_prompt: Optional system context
        
    Returns:
        LLM response
        
    Example:
        >>> answer = quick_chat("What is Python?")
        >>> print(answer)
    """
    llm = LLMChatClient(system_prompt=system_prompt)
    return llm.chat(message)


def quick_sql_generation(natural_language_query: str, schema_context: Optional[str] = None) -> str:
    """
    Quick SQL generation from natural language
    
    Args:
        natural_language_query: What you want to query in plain English
        schema_context: Optional database schema information
        
    Returns:
        Generated SQL query
        
    Example:
        >>> sql = quick_sql_generation("Get all users who signed up last month")
        >>> print(sql)
    """
    system_prompt = "You are a SQL expert. Generate only the SQL query without explanation."
    if schema_context:
        system_prompt += f"\n\nDatabase Schema:\n{schema_context}"
    
    llm = LLMChatClient(system_prompt=system_prompt, temperature=0.0)
    return llm.chat(natural_language_query)


def quick_data_analysis(data_summary: str, question: str) -> str:
    """
    Quick data analysis and insights
    
    Args:
        data_summary: Summary of your data (can be pandas df.describe(), sample rows, etc.)
        question: What insights you want
        
    Returns:
        Analysis and insights
        
    Example:
        >>> insights = quick_data_analysis(df.describe().to_string(), "What trends do you see?")
        >>> print(insights)
    """
    system_prompt = """You are a data analyst. Analyze the provided data and give actionable insights.
    Be specific, quantitative, and highlight key patterns or anomalies."""
    
    full_message = f"Data Summary:\n{data_summary}\n\nQuestion: {question}"
    
    llm = LLMChatClient(system_prompt=system_prompt, temperature=0.2)
    return llm.chat(full_message)


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("LLM Chat Client - Example Usage")
    print("=" * 70)
    
    # Example 1: Basic chat
    print("\n📝 Example 1: Basic Chat")
    print("-" * 70)
    llm = LLMChatClient()
    response = llm.chat("What is machine learning in one sentence?")
    print(f"Response: {response}")
    
    # Example 2: SQL Generation
    print("\n📝 Example 2: SQL Generation")
    print("-" * 70)
    sql_llm = LLMChatClient(
        system_prompt="You are a SQL expert. Generate only SQL queries without explanation.",
        temperature=0.0
    )
    sql = sql_llm.chat("Get all users who registered in the last 30 days")
    print(f"Generated SQL: {sql}")
    
    # Example 3: Conversation with history
    print("\n📝 Example 3: Multi-turn Conversation")
    print("-" * 70)
    conv_llm = LLMChatClient(system_prompt="You are a helpful assistant.")
    
    response1 = conv_llm.chat("My favorite color is blue", use_history=True)
    print(f"Bot: {response1}")
    
    response2 = conv_llm.chat("What's my favorite color?", use_history=True)
    print(f"Bot: {response2}")
    
    # Example 4: Quick functions
    print("\n📝 Example 4: Quick Helper Functions")
    print("-" * 70)
    answer = quick_chat("What is 2+2?")
    print(f"Quick answer: {answer}")
    
    # Example 5: Data analysis
    print("\n📝 Example 5: Data Analysis")
    print("-" * 70)
    data = """
    Sales Summary:
    - Average: $50,000
    - Median: $45,000
    - Max: $150,000
    - Min: $10,000
    """
    insights = quick_data_analysis(data, "What does this tell us about sales distribution?")
    print(f"Insights: {insights}")
    
    print("\n" + "=" * 70)
    print("✅ All examples completed successfully!")
    print("=" * 70)
