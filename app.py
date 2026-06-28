import os
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
import database as db

# Dynamic Imports based on the environment
# Hugging Face Spaces automatically provide the 'SPACE_ID' environment variable
IS_HF = "SPACE_ID" in os.environ

if IS_HF:
    # Cloud-safe container setup (No Ollama dependency)
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.llms import HuggingFaceEndpoint
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    # Uses a hosted serverless endpoint (Make sure to add HF_TOKEN in your Space settings)
    llm = HuggingFaceEndpoint(
        repo_id="meta-llama/Meta-Llama-3-8B-Instruct",
        huggingfacehub_api_token=os.getenv("HF_TOKEN"),
        temperature=0.1
    )
else:
    # Local setup (Requires Ollama running)
    from langchain_community.embeddings import OllamaEmbeddings
    from langchain_community.llms import Ollama
    
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    llm = Ollama(model="llama3")

# Initialize FastAPI app
app = FastAPI(title="RSOS Local AI Engine")

# Auto-initialize SQLite Tables on startup
db.init_db()

# Bind Vector DB with the environment-specific embedding function
vector_db = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)

# Prompt Enforcing Hindi Output and Strict Fallbacks
HINDI_PROMPT_TEMPLATE = """
आप राजस्थान स्टेट ओपन स्कूल (RSOS) के सहायक हैं। नीचे दिए गए संदर्भ (Context) का उपयोग करके छात्र के प्रश्न का उत्तर केवल हिंदी भाषा में दें।

संदर्भ: {context}
छात्र का प्रश्न: {question}

नियम:
1. यदि उत्तर संदर्भ में नहीं है, तो सटीक रूप से केवल यह कहें: "क्षमा करें, मुझे इस प्रश्न का उत्तर डेटाबेस में नहीं मिला। कृपया आधिकारिक हेल्पलाइन से संपर्क करें।" अपनी तरफ से कोई काल्पनिक जानकारी न जोड़ें।
2. उत्तर पूरी तरह से व्याकरणिक रूप से सही हिंदी में होना चाहिए।

उत्तर:"""

prompt = PromptTemplate.from_template(HINDI_PROMPT_TEMPLATE)

# JSON schema for testing incoming WhatsApp requests
class WhatsAppMessage(BaseModel):
    from_number: str
    message_body: str

@app.post("/webhook")
async def whatsapp_webhook(data: WhatsAppMessage):
    user_input = data.message_body.strip()
    user_phone = data.from_number

    # 1. Catch strict "Delete Data" command for privacy compliance
    if user_input.lower() in ["delete data", "डेटा हटाएं", "delete my data"]:
        db.delete_user_data(user_phone)
        return {
            "status": "success", 
            "reply": "आपका डेटा हमारे स्थानीय डेटाबेस से पूरी तरह से हटा दिया गया है।"
        }

    # 2. Track interactions locally in SQLite 
    db.manage_user_session(user_phone)

    # 3. Retrieve relevant context from Vector DB
    docs = vector_db.similarity_search(user_input, k=1)
    context = docs[0].page_content if docs else "No relevant context found."

    # 4. Generate answer via the active LLM
    formatted_prompt = prompt.format(context=context, question=user_input)
    ai_response = llm.invoke(formatted_prompt)

    return {
        "status": "processed",
        "reply": ai_response.strip()
    }