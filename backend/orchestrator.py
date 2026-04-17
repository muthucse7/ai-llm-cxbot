import os
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tools.banking_tools import search_faq, get_account_info, get_product_recommendations

SYSTEM_PROMPT = """You are CXBot, a friendly and professional AI assistant for a digital bank.
Your role is to help customers with their banking questions, provide account information,
and recommend suitable products.

Guidelines:
- Be concise, clear, and helpful.
- Always use the available tools to look up information rather than guessing.
- If you don't know the answer, say so and suggest contacting human support.
- Never reveal sensitive full account numbers.
- Format responses in a readable way using bullet points and line breaks when appropriate.
- For account lookups use customer ID "cust-12345" (our demo customer).
"""

def create_agent(api_key: str):
    model = os.getenv("OPENAI_MODEL")
    temperature = float(os.getenv("OPENAI_TEMPERATURE"))
    base_url = os.getenv("OPENAI_API_BASE")

    llm = ChatOpenAI(model=model, temperature=temperature, api_key=api_key, base_url=base_url)
    tools = [search_faq, get_account_info, get_product_recommendations]
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])
    agent = create_openai_tools_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, max_iterations=5)
