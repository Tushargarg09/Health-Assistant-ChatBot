import streamlit as st
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.prompts import PromptTemplate
import os

st.set_page_config(page_title="Health Assistant", layout="wide")

st.markdown("""
## Health Assistant: Your Personal Medical Report Assistant
Health Assistant is a sophisticated chatbot built using the Retrieval-Augmented Generation (RAG) framework, leveraging Google's Generative AI model Gemini-PRO. It analyzes patient-reported symptoms by processing the input data, creating a comprehensive understanding, and providing accurate medicine recommendations. This advanced approach ensures high-quality, contextually relevant responses for an efficient and effective healthcare experience.

### How It Works
Follow these simple steps to interact with Health Assistant:

1. **Enter Your API Key**: You'll need a Google API key for Health Assistant to access Google's Generative AI models. Obtain your API key here.

2. **Provide Your Symptoms**: Input your symptoms either by typing them in or uploading relevant medical documents. Health Assistant accepts multiple formats to ensure comprehensive analysis.

3. **Receive Medicine Recommendations**: After processing your symptoms, Health Assistant will suggest appropriate medicine options tailored to your condition for precise and effective treatment.
""")



api_key = st.text_input(
    "Enter your Google API Key:",
    type="password",
    key="google_api_key"
)

def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
    chunks = text_splitter.split_text(text)
    return chunks

def get_vector_store(text_chunks, api_key):
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=api_key)
    vector_store = FAISS.from_texts(text_chunks, embedding=embeddings)
    vector_store.save_local("faiss_index")

def get_conversational_chain(api_key):

    prompt_template = """
    You are a medical report assistant.

    Answer the user's question using only the provided context.

    Rules:
    - Give a short and direct answer.
    - Include exact values, units and reference ranges if available.
    - If information is missing, say "Information not found in report."
    - Do not diagnose or recommend medicines.
    - Do not invent information.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=1.0,
        timeout=30,
        max_retries=1
    )

    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    chain = create_stuff_documents_chain(model, prompt)

    return chain

def user_input(user_question, api_key):

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key
    )

    new_db = FAISS.load_local(
        "faiss_index",
        embeddings,
        allow_dangerous_deserialization=True
    )

    docs = new_db.similarity_search(user_question, k=2)

    chain = get_conversational_chain(api_key)

    try:
        with st.spinner("Generating response...", show_time=True):
            response = chain.invoke({
            "context": docs,
            "question": user_question
    })

        st.write("Reply:", response)

    except Exception as e:
        st.error(f"Request failed: {type(e).__name__}")

def main():
    st.header("Health Assistant👨‍⚕️")

    user_question = st.text_input(
        "Ask a Question from the uploaded medical documents",
        key="user_question"
    )

    if st.button("Ask Question"):
        if user_question and api_key:
            user_input(user_question, api_key)
        else:
            st.warning("Enter your API key and question.")

    with st.sidebar:
        st.title("Menu:")

        pdf_docs = st.file_uploader(
            "Upload your PDF Files",
            type=["pdf"],
            accept_multiple_files=True,
            key="pdf_uploader"
        )

        if st.button("Submit & Process", key="process_button"):
            if api_key and pdf_docs:
                with st.spinner("Processing..."):
                    raw_text = get_pdf_text(pdf_docs)
                    text_chunks = get_text_chunks(raw_text)
                    get_vector_store(text_chunks, api_key)
                    st.success("Done")
            else:
                st.warning("Enter API key and upload a PDF.")


if __name__ == "__main__":
    main()
