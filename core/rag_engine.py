
import os

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

from core.vector_store import (
    build_vector_store,
    load_vector_store,
    get_retriever
)


# Initialize Gemini
def get_llm():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key
    )


# Convert retrieved documents into text
def format_docs(docs):
    return "\n\n".join(
        [doc.page_content for doc in docs]
    )


# Common RAG prompt
def get_rag_prompt():
    return ChatPromptTemplate.from_messages([
        (
            "system",
            """You are an expert meeting assistant.
Answer the user's question based ONLY on the meeting
transcript context provided below.

If the answer is not found in the context, say:
"I could not find this information in the meeting transcript."

Always be concise and precise.
If quoting someone, mention it clearly.

Context from meeting transcript:
{context}"""
        ),
        ("human", "{question}")
    ])


# Build RAG chain using a new transcript
def build_rag_chain(transcript: str):

    # Step 1: Convert transcript into vector embeddings
    vector_store = build_vector_store(transcript)

    # Step 2: Retrieve the 4 most relevant chunks
    retriever = get_retriever(vector_store, k=4)

    # Step 3: Initialize Gemini
    llm = get_llm()

    # Step 4: Create prompt
    prompt = get_rag_prompt()

    # Step 5: Build complete RAG pipeline
    rag_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


# Load an existing vector database
def load_rag_chain():

    # Step 1: Load previously stored vector database
    vector_store = load_vector_store()

    # Step 2: Create retriever
    retriever = get_retriever(vector_store, k=4)

    # Step 3: Initialize Gemini
    llm = get_llm()

    # Step 4: Create prompt
    prompt = get_rag_prompt()

    # Step 5: Build RAG pipeline
    rag_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


# Ask a question about the transcript
def ask_question(rag_chain, question: str) -> str:

    print(f"Question: {question}")

    answer = rag_chain.invoke(question)

    print(f"Answer: {answer}")

    return answer

