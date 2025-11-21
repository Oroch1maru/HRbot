# HRBot

## Project Overview

HRBot is a ChatBot Assistant that provides answers to users based on internal HR documents.  
The system uses a Retrieval-Augmented Generation (RAG) pipeline to process documents, store vector embeddings, and generate responses from an LLM.

## User Flow

1. Admin uploads PDF documents via the admin interface.
2. The backend extracts text from the PDFs, splits it into chunks, and generates embeddings.
3. The chunks and embeddings are stored in a PostgreSQL database using the pgvector extension.
4. A user submits a question through the chat interface.
5. The system normalizes the user input, generates an embedding for the query, and performs a vector search.
6. The most relevant chunks are retrieved and combined into a prompt.
7. The prompt is sent to an LLM, which generates the final answer.
8. The response is returned and displayed to the user.

## Project Architecture

```text
/backend
    /routes
    /controllers
    /services
    /utils

/frontend

/database
