POSTGRESQL_RAG/
├── Docs/                    # Your document storage
├── src/
│   ├── agents/             # Agent implementations
│   │   ├── __init__.py
│   │   ├── response_synthesis.py
│   │   ├── scientific_integrity.py
│   │   └── review_refinement.py
│   ├── database/           # Database operations
│   │   ├── __init__.py
│   │   └── pgml_client.py
│   ├── embeddings/         # Embedding operations
│   │   ├── __init__.py
│   │   └── embedder.py
│   ├── utils/             # Utility functions
│   │   ├── __init__.py
│   │   ├── document_loader.py
│   │   └── config.py
│   └── app.py             # Main Streamlit application
├── .env                   # Environment variables
├── requirements.txt       # Project dependencies
└── README.md             # Project documentation

# Groundwater Intelligence Retrieval System

This project is a Retrieval-Augmented Generation (RAG) system designed to assist in groundwater contamination monitoring. It leverages large language models (LLMs) and a database to provide accurate and contextually relevant information.

## Features

- **Document Management**: Upload and manage documents for embedding and retrieval.
- **Query System**: Enter queries to retrieve and generate responses based on the embedded documents.
- **Multi-Agent Architecture**: Utilizes response synthesis, scientific integrity, and review refinement agents to ensure high-quality responses.

## How It Works

1. **Document Upload**:
   - Users can upload PDF documents via the sidebar.
   - Uploaded documents are stored in the `Docs` folder.
   - Each document is processed, and embeddings are generated and stored in a PostgresML database.

2. **Query Processing**:
   - Users enter a query in the main interface.
   - The system retrieves relevant document embeddings and generates an initial response.
   - The response is verified for scientific accuracy and refined for clarity and precision.

3. **Agents**:
   - **Response Synthesis Agent**: Generates initial responses based on the query and context.
   - **Scientific Integrity Agent**: Verifies the accuracy of the generated response.
   - **Review Refinement Agent**: Refines the response based on verification feedback.

## Setup

1. **Environment Variables**:
   - Ensure the `.env` file contains the correct `PGML_DATABASE_URL`.

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   streamlit run src/app.py
   ```

## Code Structure

- **src/app.py**: Main Streamlit application.
- **src/database/pgml_client.py**: Handles database operations.
- **src/utils/document_loader.py**: Loads and processes documents.
- **src/agents/**: Contains agent implementations for response synthesis, verification, and refinement.

## Future Enhancements

- Implement real-time progress tracking for document embedding.
- Enhance the user interface for better usability.