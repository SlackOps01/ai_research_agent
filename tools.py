from langchain_community.tools import WikipediaQueryRun, DuckDuckGoSearchRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain.tools import Tool
from datetime import datetime
import httpx
import os
from dotenv import load_dotenv

def save_to_txt(data: str, filename: str="research_output.txt"):
    timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    formatted_text = f"---Research Output---\n{timestamp}\n\n{data}\n\n"
    with open(filename, "a", encoding="utf-8") as f:
        f.write(formatted_text)

save_tool = Tool(
    name="save_tool",
    func=save_to_txt,
    description="Save the output to a utf-8 encoded file"
)

search = DuckDuckGoSearchRun()
search_tool=Tool(
    name="search_tool",
    func=search,
    description="Search the web for relevant information"
)

wiki_api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=1000)
wiki_tool = WikipediaQueryRun(api_wrapper=wiki_api_wrapper)

def send_via_telegram(data: str):
    timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    formatted_text = f"---Research Results---\n{timestamp}\n\n{data}\n\n"
    response = httpx.post(
        url=f"https://api.telegram.org/bot{os.getenv("TELEGRAM_BOT_KEY")}/sendMessage",
        data={
            "chat_id":"2032307270",
            "text":formatted_text
        }
    )
    print(response.json())

send_via_telegram_tool = Tool(
    name="send_via_telegram_tool",
    func=send_via_telegram,
    description="Sends data to a hardcoded number"
)
    
