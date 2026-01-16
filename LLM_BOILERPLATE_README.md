# LLM Chat Integration Boilerplate 🤖

A clean, production-ready, reusable boilerplate for integrating Azure OpenAI Chat capabilities into any eBay application via pychomsky.

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Features](#features)
- [Usage Examples](#usage-examples)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
pip install pychomsky==0.3.19.dev1 --extra-index-url https://artifactory.corp.ebay.com/artifactory/api/pypi/pypi-coreai/simple
```

### 2. Copy the Boilerplate

Copy `llm_chat_boilerplate.py` to your project directory.

### 3. Start Using

```python
from llm_chat_boilerplate import LLMChatClient

# Create client
llm = LLMChatClient()

# Get response
response = llm.chat("What is machine learning?")
print(response)
```

**That's it!** 🎉

---

## 📦 Installation

### Prerequisites

- Python 3.8+
- Access to eBay's internal network (VPN or on-campus)
- pychomsky library from eBay's Artifactory

### Install Command

```powershell
# Install pychomsky from eBay's Artifactory
pip install pychomsky==0.3.19.dev1 --extra-index-url https://artifactory.corp.ebay.com/artifactory/api/pypi/pypi-coreai/simple

# No other dependencies needed - pychomsky includes everything
```

---

## ✨ Features

- ✅ **Simple API** - Chat with just one line of code
- ✅ **Conversation History** - Multi-turn conversations with context
- ✅ **Flexible Configuration** - Override system prompts, temperature, tokens
- ✅ **Proxy Support** - Works on VPN or with proxy
- ✅ **Error Handling** - Graceful error handling and informative messages
- ✅ **Production Ready** - Type hints, documentation, and best practices
- ✅ **Quick Helper Functions** - Fast prototyping functions included
- ✅ **Zero External Config** - No .env files or config files needed

---

## 📚 Usage Examples

### Example 1: Basic Chat

```python
from llm_chat_boilerplate import LLMChatClient

llm = LLMChatClient()
response = llm.chat("Explain quantum computing in simple terms")
print(response)
```

### Example 2: SQL Generation

```python
from llm_chat_boilerplate import LLMChatClient

# Create a specialized SQL generator
sql_llm = LLMChatClient(
    system_prompt="You are a SQL expert. Generate only SQL queries.",
    temperature=0.0  # More deterministic for code generation
)

# Generate SQL
sql = sql_llm.chat("Get all orders from last month with amount > $100")
print(sql)
```

### Example 3: Data Analysis

```python
from llm_chat_boilerplate import LLMChatClient
import pandas as pd

# Your data
df = pd.read_csv("sales_data.csv")
data_summary = df.describe().to_string()

# Analyze with LLM
analyst_llm = LLMChatClient(
    system_prompt="You are a data analyst. Provide actionable insights.",
    temperature=0.2
)

insights = analyst_llm.chat(f"""
Analyze this data and provide insights:

{data_summary}

What trends do you see?
""")

print(insights)
```

### Example 4: Multi-turn Conversation

```python
from llm_chat_boilerplate import LLMChatClient

llm = LLMChatClient()

# First message
response1 = llm.chat("My name is Alice and I work in data science", use_history=True)
print(response1)

# Second message - uses context from first
response2 = llm.chat("What's my name and what do I do?", use_history=True)
print(response2)  # Will remember "Alice" and "data science"

# Clear history when starting new topic
llm.clear_history()
```

### Example 5: Quick Helper Functions

```python
from llm_chat_boilerplate import quick_chat, quick_sql_generation, quick_data_analysis

# Quick one-off questions
answer = quick_chat("What is the capital of France?")

# Quick SQL generation
sql = quick_sql_generation("Get top 10 customers by revenue")

# Quick data analysis
insights = quick_data_analysis(
    data_summary="Average: $50k, Median: $45k, Max: $150k",
    question="What does this distribution tell us?"
)
```

### Example 6: Custom Configuration

```python
from llm_chat_boilerplate import LLMChatClient

# Full customization
llm = LLMChatClient(
    model_name="azure-chat-completions-gpt-5-2025-08-07-sandbox",
    system_prompt="You are a Python expert.",
    temperature=0.3,
    max_tokens=1500,
    use_proxy=False  # Set to True if not on VPN
)

response = llm.chat("Write a Python function to sort a list")
print(response)
```

---

## 📖 API Reference

### Class: `LLMChatClient`

Main class for LLM interactions.

#### Constructor

```python
LLMChatClient(
    model_name: str = "azure-chat-completions-gpt-5-2025-08-07-sandbox",
    system_prompt: Optional[str] = None,
    temperature: float = 0.1,
    max_tokens: int = 2000,
    use_proxy: bool = False,
    proxy_url: str = "http://httpproxy-tcop.vip.ebay.com:80"
)
```

**Parameters:**
- `model_name`: Azure OpenAI model to use
- `system_prompt`: Default system prompt for all conversations
- `temperature`: Randomness (0=deterministic, 1=creative)
- `max_tokens`: Maximum response length
- `use_proxy`: Whether to use eBay proxy (False if on VPN)
- `proxy_url`: Proxy URL if use_proxy is True

#### Methods

##### `chat(user_message, system_prompt=None, temperature=None, max_tokens=None, use_history=False)`

Send a message and get a response.

**Parameters:**
- `user_message` (str): Your question/message
- `system_prompt` (Optional[str]): Override default system prompt
- `temperature` (Optional[float]): Override default temperature
- `max_tokens` (Optional[int]): Override default max tokens
- `use_history` (bool): Include conversation history

**Returns:** `str` - The LLM's response

##### `generate_completion(system_prompt, user_prompt, temperature=None, max_tokens=None)`

Compatible with traditional prompt patterns.

**Returns:** `str` - Generated response

##### `add_message(role, content)`

Add a message to conversation history.

**Parameters:**
- `role` (str): 'user', 'assistant', or 'system'
- `content` (str): Message content

##### `clear_history()`

Clear conversation history.

##### `get_history()`

Get current conversation history.

**Returns:** `List[Dict[str, str]]` - Conversation history

---

### Helper Functions

#### `quick_chat(message, system_prompt=None)`

One-off chat without creating a client.

```python
answer = quick_chat("What is 2+2?")
```

#### `quick_sql_generation(natural_language_query, schema_context=None)`

Generate SQL from natural language.

```python
sql = quick_sql_generation("Get all users from California")
```

#### `quick_data_analysis(data_summary, question)`

Analyze data and get insights.

```python
insights = quick_data_analysis(df.describe().to_string(), "What trends do you see?")
```

---

## ⚙️ Configuration

### Network Configuration

**On VPN (Recommended):**
```python
llm = LLMChatClient(use_proxy=False)  # Default
```

**Without VPN (using proxy):**
```python
llm = LLMChatClient(
    use_proxy=True,
    proxy_url="http://httpproxy-tcop.vip.ebay.com:80"
)
```

### Temperature Guidelines

| Use Case | Recommended Temperature |
|----------|------------------------|
| SQL Generation | 0.0 - 0.1 |
| Code Generation | 0.1 - 0.2 |
| Data Analysis | 0.2 - 0.4 |
| Creative Writing | 0.7 - 1.0 |
| General Chat | 0.3 - 0.5 |

### Token Limits

- **Short responses**: 500-1000 tokens
- **Medium responses**: 1000-2000 tokens (default)
- **Long responses**: 2000-4000 tokens

---

## 🎯 Best Practices

### 1. Use Appropriate System Prompts

```python
# ✅ Good - Specific and clear
llm = LLMChatClient(system_prompt="You are a SQL expert. Generate only SQL queries without explanation.")

# ❌ Bad - Too vague
llm = LLMChatClient(system_prompt="You are helpful.")
```

### 2. Set Temperature Based on Task

```python
# For deterministic tasks (SQL, code)
llm = LLMChatClient(temperature=0.0)

# For creative tasks (analysis, writing)
llm = LLMChatClient(temperature=0.5)
```

### 3. Use History Wisely

```python
# ✅ Good - Clear history when changing topics
llm.chat("Tell me about Python", use_history=True)
llm.clear_history()
llm.chat("Tell me about Java", use_history=True)

# ❌ Bad - History gets too long and confusing
for i in range(100):
    llm.chat(f"Question {i}", use_history=True)  # History grows unbounded
```

### 4. Handle Errors Gracefully

```python
try:
    llm = LLMChatClient()
    response = llm.chat("Your question")
except Exception as e:
    print(f"Error: {e}")
    # Fallback logic
```

### 5. Reuse Client Instances

```python
# ✅ Good - Create once, use many times
llm = LLMChatClient()
for question in questions:
    response = llm.chat(question)

# ❌ Bad - Creating new instance each time
for question in questions:
    llm = LLMChatClient()  # Wasteful
    response = llm.chat(question)
```

---

## 🔧 Troubleshooting

### Issue: "Module 'pychomsky' not found"

**Solution:**
```powershell
pip install pychomsky==0.3.19.dev1 --extra-index-url https://artifactory.corp.ebay.com/artifactory/api/pypi/pypi-coreai/simple
```

### Issue: "Connection timeout" or "Proxy error"

**Solution 1 - If on VPN:**
```python
llm = LLMChatClient(use_proxy=False)  # Don't use proxy when on VPN
```

**Solution 2 - If not on VPN:**
```python
llm = LLMChatClient(use_proxy=True)  # Use proxy when not on VPN
```

### Issue: "Response is too long/truncated"

**Solution:**
```python
llm = LLMChatClient(max_tokens=4000)  # Increase token limit
```

### Issue: "Responses are inconsistent"

**Solution:**
```python
llm = LLMChatClient(temperature=0.0)  # Lower temperature for consistency
```

---

## 📝 Examples for Common Use Cases

### Use Case 1: Text-to-SQL System

```python
from llm_chat_boilerplate import LLMChatClient

schema = """
Tables:
- users (id, name, email, created_at)
- orders (id, user_id, amount, order_date)
- products (id, name, price, category)
"""

sql_gen = LLMChatClient(
    system_prompt=f"You are a SQL expert. Generate PostgreSQL queries.\n\nSchema:\n{schema}",
    temperature=0.0
)

# Generate queries
query1 = sql_gen.chat("Get all orders from last month")
query2 = sql_gen.chat("Find top 5 customers by total spend")
```

### Use Case 2: Data Analyst Assistant

```python
from llm_chat_boilerplate import LLMChatClient
import pandas as pd

analyst = LLMChatClient(
    system_prompt="You are a data analyst. Provide insights with specific numbers and recommendations.",
    temperature=0.2
)

# Analyze data
df = pd.read_csv("sales.csv")
summary = f"""
Sales Data Summary:
- Total Records: {len(df)}
- Average Sale: ${df['amount'].mean():.2f}
- Median Sale: ${df['amount'].median():.2f}
- Top Category: {df['category'].mode()[0]}
"""

insights = analyst.chat(f"{summary}\n\nWhat are the key insights and recommendations?")
print(insights)
```

### Use Case 3: Interactive Chatbot

```python
from llm_chat_boilerplate import LLMChatClient

bot = LLMChatClient(
    system_prompt="You are a friendly customer support assistant for eBay.",
    temperature=0.4
)

print("Chatbot ready! Type 'quit' to exit.")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() == 'quit':
        break
    
    response = bot.chat(user_input, use_history=True)
    print(f"Bot: {response}")
```

---

## 📄 License

Internal eBay use only.

---

## 🤝 Contributing

To improve this boilerplate:
1. Test with your use case
2. Submit feedback or improvements
3. Share with other teams

---

## 📞 Support

For issues with:
- **pychomsky**: Contact Core AI team
- **This boilerplate**: Contact the Data Analytics team
- **Azure OpenAI access**: Contact your manager

---

**Happy Building! 🚀**
