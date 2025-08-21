import os
os.environ['USER_AGENT'] = 'myagent'
import requests
from bs4 import BeautifulSoup
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage
from utils.load_json import load_json
from agents.profile_manager import ProfileManager
import chromadb
from chromadb import Client

class WebsiteExpert:
    def __init__(self,model,topic,topics):
        self.model = model
        self.topic = topic
        self.topics = topics
        self.data_urls = load_json("data/urls.json")
        self.profile_manager = ProfileManager(model)
        self.client = Client()
        print("Website Expert Initialized")

    def find_category_urls(self):
        for t in self.data_urls:
            if t['categoria'] == self.topic:
                print("Categoría encontrada", t['categoria'])
                return t['urls']
        print('No se encontraron URLS del tema.')
        return None  

    def answer(self,human_query,api):
        chromadb.api.client.SharedSystemClient.clear_system_cache()
        urls = self.find_category_urls()
        all_documents = []
        if urls:
            # Iteramos sobre cada URL y cargamos los datos
            for url in urls:
                try:
                    data = self._load_url_as_documents(url)
                except Exception as e:
                    print(f"Error al cargar {url}: {e}")
                    continue
                # Aseguramos que data es una lista de Document, si no, la convertimos
                if isinstance(data, list):
                    all_documents.extend(data)
                elif isinstance(data, Document):
                    all_documents.append(data)
                elif isinstance(data, str):
                    all_documents.append(Document(page_content=data, metadata={"source": url}))
                elif data == 0 or data is None:
                    continue
                else:
                    print(f"Tipo de dato inesperado para {url}: {type(data)}")
                    continue

            # Dividimos todos los documentos en trozos
            print(all_documents)
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=0)
            # split_documents espera una lista de Document, no de str
            all_splits = text_splitter.split_documents(all_documents)

            # Creamos el vectorstore a partir de los documentos divididos
            vectorstore = Chroma.from_documents(
                documents=all_splits,
                embedding=OpenAIEmbeddings(api_key=api),
                client=Client()
            )

            # k is the number of chunks to retrieve
            retriever = vectorstore.as_retriever(k=4)

            docs = retriever.invoke(human_query)

            SYSTEM_TEMPLATE = """
Contesta la consulta del usuario basada en el contexto proporcionado.
Si la pregunta no tiene que ver con uno de estos temas {topics}, contesta "No sé".
Puede que el usuario quiera recomendaciones en base al contexto proporcionado. Para dar una respuesta acertada en esos casos, también te proporcionaré la información del usuario:
{client_info}

<contexto proporcionado>
{context}
</contexto proporcionado>
            """

            question_answering_prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        SYSTEM_TEMPLATE,
                    ),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )

            document_chain = create_stuff_documents_chain(self.model, question_answering_prompt)

            answer = document_chain.invoke(
                {
                    "context": docs,
                    "topics": self.topics,
                    "client_info": self.profile_manager.client_info,
                    "messages": [
                        HumanMessage(content=human_query)
                    ],
                }
            )
            return answer

    def _load_url_as_documents(self, url: str):
        path = f"data/datos_sint.json"
        if not os.path.exists(path):
            print(f"El archivo {path} no existe. Creando uno nuevo.")
            return 0
        # read the file
        with open(path, 'r', encoding='utf-8') as file:
            data = file.read()
        # json to dict
        data = load_json(path)
        # check if the url is in the data
        if url in data:
            print(f"Cargando datos de la URL: {url}")
            return data[url]
        else:
            print(f"La URL {url} no se encuentra en el archivo {path}.")
            return []