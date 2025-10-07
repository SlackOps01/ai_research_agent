from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from tools import search_tool, wiki_tool, save_tool, send_via_telegram_tool

load_dotenv()

API_KEY = os.getenv("API_KEY")

class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]

llm = ChatOpenAI(
    api_key=API_KEY,
    base_url="https://openrouter.ai/api/v1",
    model='z-ai/glm-4.5-air:free'
)

tools = [wiki_tool, search_tool, save_tool, send_via_telegram_tool]

parser = PydanticOutputParser(pydantic_object=ResearchResponse)

prompt = ChatPromptTemplate(
    [
        (
            "system",
            """
            You are a helpful research assistant that will help me generate detailed research papers,
            You are going to use all tools at your disposal to make this happen and you will save the results of the into a txt file with the required tools,
            Do not save in JSON, save in a human readable format i.e multiple lines, headings, paragraphs etc.
            It is mandatory you use the save_tool!,
            Also feel free to use emojis in the paper,
            It is also necessary you send the result via the send_via_telegram_tool in a telegram friendly format similar to how the save to file aspect works,
            The telegram message should be less than 4096 characters
            Make sure the data written to the file is properly formatted (utf-8) so that it is easily  humanly readable, i.e multiple lines, multiple paragraphs and headings if needed,
            Wrap the output in this format with no other text\n{format_instructions}
            """
        ),
        ("placeholder", "{chat_instructions}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}")
    ]
).partial(format_instructions=parser.get_format_instructions())



agent = create_tool_calling_agent(
    llm=llm,
    tools=tools, 
    prompt=prompt
)

agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

query = input("Enter your research question: ")

response = agent_executor.invoke({"query":query})

try:
    structured_output = parser.parse(response.get("output"))
except Exception as e:
    print(f"An error occured {e}", response)


