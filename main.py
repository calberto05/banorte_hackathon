from agents.chatbot import Chatbot
from langchain_openai import ChatOpenAI
from langchain_core.caches import BaseCache  # Ensure BaseCache is defined for Pydantic
import dotenv
import os
dotenv.load_dotenv()

def main(message):
   # Set up the API key and initialize the model
    API = os.getenv("API_KEY")
    # Rebuild Pydantic model refs to avoid 'class not fully defined' error
    ChatOpenAI.model_rebuild()
    model = ChatOpenAI(model="gpt-4o", openai_api_key=API)
    chatbot = Chatbot(model)

    conversation = True
    while conversation:
        chatbot.verify_topics()
        human_query = message
        answer = chatbot.chat(human_query,API)
        return answer
