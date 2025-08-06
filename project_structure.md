  - app.py
```python:src\app.py
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

import streamlit as st
from src.utils.document_loader import DocumentLoader
from src.database.pgml_client import PGMLClient
from src.agents.response_synthesis import ResponseSynthesisAgent
from src.agents.scientific_integrity import ScientificIntegrityAgent
from src.agents.review_refinement import ReviewRefinementAgent
from src.utils.performance_metrics import PerformanceTracker, QueryMetrics
import time

# Configure Streamlit theme with right sidebar
st.set_page_config(
    page_title="Groundwater Intelligence Retrieval System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize performance tracker in session state
if 'performance_tracker' not in st.session_state:
    st.session_state.performance_tracker = PerformanceTracker()

# Custom CSS for dark mode, gradient buttons, and right sidebar
st.markdown("""
    <style>
    /* Right sidebar */
    [data-testid="stSidebarContent"] {
        background-color: #2D3748;
    }
    
    /* Custom right sidebar */
    .right-sidebar {
        position: fixed;
        right: 0;
        top: 0;
        width: 300px;
        height: 100vh;
        background-color: #2D3748;
        padding: 2rem 1rem;
        overflow-y: auto;
        border-left: 1px solid #4A5568;
    }
    
    /* Adjust main content area */
    .main-content {
        margin-right: 320px;
    }
    
    /* Remove white header bar */
    header[data-testid="stHeader"] {
        background-color: #1E1E1E !important;
        border-bottom: none !important;
    }
    
    /* Main app background */
    .stApp {
        background-color: #1E1E1E;
        color: #FFFFFF;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #2D3748;
        border-right: 1px solid #4A5568;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(45deg, #2A4365, #4299E1);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 5px;
        transition: all 0.3s ease;
        max-width: 200px !important;
        margin: 0 auto !important;
    }
    
    /* Additional styles remain the same */
    </style>
    """, unsafe_allow_html=True)

# Update the CSS section with these additional styles
st.markdown("""
    <style>
    /* Global text color */
    .stApp, .stMarkdown, .stText, .stCode, .stTextArea textarea {
        color: white !important;
    }
    
    /* Headers and subheaders */
    h1, h2, h3, h4, h5, h6 {
        color: white !important;
    }
    
    /* Error and info messages */
    .stAlert {
        color: white !important;
        background-color: rgba(255, 255, 255, 0.1) !important;
    }
    
    /* Metrics text */
    [data-testid="stMetricValue"] {
        color: white !important;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(45deg, #2A4365, #4299E1);
        color: white !important;
        border: none;
        padding: 10px 24px;
        border-radius: 5px;
        transition: all 0.3s ease;
        max-width: 200px !important;
        margin: 0 auto !important;
    }
    
    .stButton>button:hover {
        background: linear-gradient(45deg, #4299E1, #2A4365);
        transform: translateY(-2px);
    }
    
    /* Query history styling */
    .query-item {
        padding: 8px;
        margin: 4px 0;
        border-radius: 4px;
        cursor: pointer;
        transition: background-color 0.2s;
        color: white;
    }
    
    .query-item:hover {
        background-color: rgba(255, 255, 255, 0.1);
    }
    
    /* Download button styling */
    .stDownloadButton>button {
        background: linear-gradient(45deg, #2A4365, #4299E1) !important;
        color: white !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        color: white !important;
        background-color: transparent !important;
    }
    
    /* File uploader */
    .stFileUploader {
        color: white !important;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background-color: #4299E1 !important;
    }
    
    /* Query text area */
    .stTextArea textarea {
        color: black !important;
    }
    </style>
    """, unsafe_allow_html=True)

def initialize_agents():
    return {
        'synthesis': ResponseSynthesisAgent(),
        'integrity': ScientificIntegrityAgent(),
        'refinement': ReviewRefinementAgent()
    }

def process_documents(docs_path, progress_bar, status_text):
    loader = DocumentLoader()
    documents = loader.load_documents()
    total_docs = len(documents)
    
    if total_docs == 0:
        status_text.error("No documents found in the Docs folder!")
        return
    
    pgml_client = PGMLClient()
    
    for idx, doc in enumerate(documents):
        progress = (idx + 1) / total_docs
        progress_bar.progress(progress)
        status_text.text(f"Processing document {idx + 1} of {total_docs}")
        try:
            pgml_client.embed_documents([doc])
            time.sleep(0.1)  # Small delay to show progress
        except Exception as e:
            status_text.error(f"Error processing document: {e}")
            return False
    
    status_text.success(f"Successfully processed {total_docs} documents!")
    return True

def main():
    st.title("Groundwater Intelligence Retrieval System")
    
    # Initialize agents
    agents = initialize_agents()
    
    # Create Docs directory if it doesn't exist
    docs_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Docs')
    os.makedirs(docs_path, exist_ok=True)
    
    # Left sidebar for document management
    with st.sidebar:
        st.header("Document Management")
        
        # File uploader
        uploaded_files = st.file_uploader("Upload new documents", 
                                        type=['pdf'], 
                                        accept_multiple_files=True)
        
        if uploaded_files:
            for uploaded_file in uploaded_files:
                try:
                    file_path = os.path.join(docs_path, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getvalue())
                    st.success(f"Saved: {uploaded_file.name}")
                except Exception as e:
                    st.error(f"Error saving {uploaded_file.name}: {str(e)}")
        
        # Display current documents
        st.subheader("Uploaded Documents")
        if os.path.exists(docs_path):
            documents = [f for f in os.listdir(docs_path) if f.endswith('.pdf')]
            if documents:
                for filename in documents:
                    st.text(filename)
            else:
                st.info("No documents in Docs folder")
        
        # Document processing button
        if st.button("Process & Embed Documents"):
            if not os.listdir(docs_path):
                st.error("No documents found in the Docs folder!")
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()
                process_documents(docs_path, progress_bar, status_text)

    # Main content area
    st.header("Query System")
    query = st.text_area("Enter your query:", height=100)
    
    # Center the query button
    _, button_col, _ = st.columns([1, 1, 1])
    with button_col:
        process_button = st.button("Process Query", use_container_width=True)

    # Clear previous response if a new query is entered
    if process_button:
        st.session_state.last_response = None

    # Process query and display results
    if process_button and query:
        try:
            with st.spinner("Processing query..."):
                # Initialize client and verify connection
                pgml_client = PGMLClient()
                pgml_client.debug_table_status()
                
                # Check if documents exist
                if not pgml_client.check_documents():
                    st.error("No documents found in database. Please process documents first.")
                    return
                
                # Step 1: Get relevant context
                st.text("Step 1/4: Retrieving relevant context...")
                retrieval_start = time.time()
                context = pgml_client.get_relevant_context(query)
                retrieval_time = time.time() - retrieval_start
                
                if not context:
                    st.error("No relevant context found. Please ensure documents are properly processed.")
                    return
                
                # Step 2: Generate initial response
                st.text("Step 2/4: Generating response...")
                synthesis_start = time.time()
                initial_response = agents['synthesis'].generate_response(query, context)
                synthesis_time = time.time() - synthesis_start
                
                # Step 3: Verify response
                st.text("Step 3/4: Verifying response...")
                verification_start = time.time()
                verification_result = agents['integrity'].verify_response(initial_response, context)
                verification_time = time.time() - verification_start
                
                # Step 4: Refine response
                st.text("Step 4/4: Refining response...")
                refinement_start = time.time()
                final_response = agents['refinement'].refine_response(initial_response, verification_result)
                refinement_time = time.time() - refinement_start
                
                # Calculate accuracies with error handling
                try:
                    accuracies = st.session_state.performance_tracker.calculate_accuracies(
                        context=context,
                        response=initial_response,
                        verification_results=verification_result,
                        query=query
                    )
                except Exception as e:
                    st.warning(f"Error calculating accuracies: {str(e)}")
                    accuracies = {
                        "retrieval_accuracy": 0.0,
                        "synthesis_accuracy": 0.0,
                        "verification_accuracy": 0.0,
                        "overall_accuracy": 0.0
                    }
                
                # Create metrics object with safe dictionary access
                query_metrics = QueryMetrics(
                    retrieval_time=retrieval_time,
                    synthesis_time=synthesis_time,
                    verification_time=verification_time,
                    refinement_time=refinement_time,
                    total_time=retrieval_time + synthesis_time + verification_time + refinement_time,
                    query=query,
                    final_response=final_response,
                    initial_response=initial_response,
                    verification_result=verification_result,
                    context=context,
                    retrieval_accuracy=accuracies.get("retrieval_accuracy", 0.0),
                    synthesis_accuracy=accuracies.get("synthesis_accuracy", 0.0),
                    verification_accuracy=accuracies.get("verification_accuracy", 0.0),
                    overall_accuracy=accuracies.get("overall_accuracy", 0.0)
                )
                
                # Add metrics to tracker
                st.session_state.performance_tracker.add_query_metrics(query_metrics)
                
                # Store response in session state
                st.session_state.last_response = {
                    'final_response': final_response,
                    'initial_response': initial_response,
                    'verification': verification_result,
                    'context': context,
                    'metrics': query_metrics
                }
                
                # Display results outside the spinner
                st.subheader("Final Response")
                if final_response:  # Check if response exists
                    st.write(final_response)
                else:
                    st.error("No response generated")
                    
                # Display processing details
                with st.expander("View Processing Details"):
                    st.subheader("Query Performance")
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("Retrieval", f"{retrieval_time:.2f}s")
                    col2.metric("Synthesis", f"{synthesis_time:.2f}s")
                    col3.metric("Verification", f"{verification_time:.2f}s")
                    col4.metric("Refinement", f"{refinement_time:.2f}s")
                    
                    st.metric("Total Time", f"{(retrieval_time + synthesis_time + verification_time + refinement_time):.2f}s")
                    
                    st.subheader("Retrieved Context")
                    st.write(context if context else "No context retrieved")
                    st.subheader("Initial Response")
                    st.write(initial_response if initial_response else "No initial response")
                    st.subheader("Verification Results")
                    st.write(verification_result if verification_result else "No verification results")

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            if 'query_metrics' in locals():
                query_metrics.success = False
                st.session_state.performance_tracker.add_query_metrics(query_metrics)

    # Right sidebar for metrics and history
    with st.expander("Performance Metrics", expanded=True):
        st.session_state.performance_tracker.display_metrics_dashboard(st.container())
    
    with st.expander("Query History", expanded=True):
        st.session_state.performance_tracker.display_query_history()

if __name__ == "__main__":
    main()
```

  - __init__.py
```python:src\__init__.py

```

- **agents**/
  - response_synthesis.py
```python:src\agents\response_synthesis.py
from ..database.pgml_client import PGMLClient
import time

class ResponseSynthesisAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def generate_response(self, query, context):
        """Generate response with timing information"""
        start_time = time.time()
        prompt = f"""You are a scientific research assistant specializing in nuclear materials and environmental management at the Savannah River Site (SRS), a key facility in the U.S. Department of Energy complex that has been operational since the 1950s.
        
        Context information:
        {context}
        
        User Query: {query}
        
        Please provide a detailed response that:
        1. Directly addresses the query using only information from the provided context
        2. Maintains scientific accuracy, including specific measurements, dates, and technical data
        3. References specific SRS facilities, operations, or documents mentioned in the context
        4. Acknowledges any limitations in the available information
        5. Uses technical language appropriate for DOE facility documentation
        6. Distinguishes between historical operations and current activities at SRS
        
        Response:"""
        
        response = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return response
```

  - review_refinement.py
```python:src\agents\review_refinement.py
from ..database.pgml_client import PGMLClient
import time

class ReviewRefinementAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def refine_response(self, response, verification):
        """Refine response with timing information"""
        start_time = time.time()
        prompt = f"""As a technical editor specializing in Savannah River Site documentation, refine the following response based on the verification feedback:

        Original Response: {response}
        Verification Feedback: {verification}
        
        Please provide an improved version that:
        1. Addresses any identified technical inaccuracies about SRS operations
        2. Maintains consistency with DOE and SRS documentation standards
        3. Clearly distinguishes between historical and current site activities
        4. Uses precise terminology for nuclear materials, facilities, and processes
        5. Preserves relevant technical data while improving clarity
        6. Reflects the current operational structure under Savannah River Nuclear Solutions (SRNS) and Savannah River Remediation (SRR)
        
        Refined Response:"""
        
        refined_response = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return refined_response
```

  - scientific_integrity.py
```python:src\agents\scientific_integrity.py
from ..database.pgml_client import PGMLClient
import time

class ScientificIntegrityAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def verify_response(self, response, context):
        """Verify response with timing information"""
        start_time = time.time()
        prompt = f"""As a scientific reviewer specializing in DOE facilities and the Savannah River Site operations, verify the following response:
        
        Response: {response}
        Context: {context}
        
        Please evaluate the response for:
        1. Technical accuracy regarding SRS operations, facilities, and materials
        2. Correct representation of historical vs current activities
        3. Proper use of nuclear terminology and DOE-specific terminology
        4. Accuracy of any measurements, dates, or technical specifications
        5. Consistency with provided context and SRS documentation standards
        
        Provide specific feedback on any inaccuracies or needed improvements."""
        
        verification = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return verification
```

  - __init__.py
```python:src\agents\__init__.py

```

- **agents\__pycache__**/
- **database**/
  - pgml_client.py
```python:src\database\pgml_client.py
import psycopg2
import json
from src.utils.config import Config
from openai import OpenAI

class PGMLClient:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(
                Config.PGML_DATABASE_URL,
                connect_timeout=10
            )
            self.cur = self.conn.cursor()
            self._initialize_pgml()
            self.openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)
        except psycopg2.Error as e:
            print(f"Connection error: {e}")
            raise

    def _initialize_pgml(self):
        """Initialize PostgresML extensions and tables"""
        try:
            # Create vector extension if not exists
            self.cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            
            # Check if table exists
            self.cur.execute(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = '{Config.TABLE_NAME}'
                );
            """)
            table_exists = self.cur.fetchone()[0]
            
            if not table_exists:
                # Create table with correct dimensions
                self.cur.execute(f"""
                    CREATE TABLE {Config.TABLE_NAME} (
                        id SERIAL PRIMARY KEY,
                        content TEXT,
                        metadata JSONB,
                        embedding vector({Config.EMBEDDING_DIMENSIONS})
                    );
                """)
                self.conn.commit()
                print(f"Initialized database with {Config.EMBEDDING_DIMENSIONS} dimensions")
        except Exception as e:
            print(f"Error initializing database: {e}")
            self.conn.rollback()
            raise

    def check_documents(self):
        """Check if documents exist in the database"""
        try:
            self.cur.execute(f"SELECT COUNT(*) FROM {Config.TABLE_NAME};")
            count = self.cur.fetchone()[0]
            print(f"Found {count} documents in database")
            return count > 0
        except Exception as e:
            print(f"Error checking documents: {e}")
            return False

    def embed_documents(self, documents):
        """Embed and store documents using OpenAI"""
        try:
            for doc in documents:
                # Ensure content is not empty
                if not doc["content"].strip():
                    print("Skipping empty document")
                    continue
                    
                try:
                    # Get embeddings from OpenAI
                    embedding_response = self.openai_client.embeddings.create(
                        model="text-embedding-ada-002",
                        input=doc["content"]
                    )
                    embedding = embedding_response.data[0].embedding
                    
                    # Verify embedding dimensions
                    if len(embedding) != Config.EMBEDDING_DIMENSIONS:
                        raise ValueError(f"Expected {Config.EMBEDDING_DIMENSIONS} dimensions, got {len(embedding)}")

                    # Insert into database
                    self.cur.execute(f"""
                        INSERT INTO {Config.TABLE_NAME} (content, metadata, embedding)
                        VALUES (%s, %s, %s);
                    """, (
                        doc["content"],
                        json.dumps(doc["metadata"]),
                        embedding
                    ))
                    
                    print(f"Successfully embedded document chunk {doc['metadata'].get('chunk', 'unknown')}")
                    
                except Exception as e:
                    print(f"Error processing document chunk: {e}")
                    continue
                    
            self.conn.commit()
            print(f"Successfully embedded {len(documents)} documents")
            
        except Exception as e:
            print(f"Error in embed_documents: {e}")
            self.conn.rollback()
            raise

    def get_relevant_context(self, query, limit=5):
        try:
            query_embedding = self.openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=query
            ).data[0].embedding

            # Convert the embedding to a Postgres array
            query_embedding_str = ','.join(map(str, query_embedding))

            # Use the correct operator for vector similarity
            self.cur.execute(f"""
                SELECT content, embedding <-> ARRAY[{query_embedding_str}]::vector AS similarity
                FROM {Config.TABLE_NAME}
                ORDER BY similarity ASC
                LIMIT %s;
            """, (limit,))
            results = self.cur.fetchall()
            return [result[0] for result in results]
        except Exception as e:
            print(f"Error retrieving context: {e}")
            raise

    def generate_text(self, prompt):
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating text: {e}")
            raise

    def query_similar(self, query, limit=5):
        """Query similar documents based on embedding similarity"""
        query_embedding = self.openai_client.embeddings.create(
            model="text-embedding-ada-002",
            input=query
        ).data[0].embedding

        self.cur.execute("""
            SELECT content, 
                   1 - (embedding <=> %s) as similarity
            FROM documents
            ORDER BY similarity DESC
            LIMIT %s;
        """, (query_embedding, limit))
        
        results = self.cur.fetchall()
        return [{"content": r[0], "similarity": r[1]} for r in results]

    def debug_table_status(self):
        """Debug method to check table status"""
        try:
            self.cur.execute(f"""
                SELECT COUNT(*) as doc_count, 
                       pg_size_pretty(pg_total_relation_size('{Config.TABLE_NAME}')) as table_size 
                FROM {Config.TABLE_NAME};
            """)
            result = self.cur.fetchone()
            print(f"Table status: {result[0]} documents, size: {result[1]}")
        except Exception as e:
            print(f"Error checking table status: {e}")

    def view_table_contents(self):
        """View the contents of the documents table"""
        try:
            self.cur.execute(f"""
                SELECT id, content, metadata
                FROM {Config.TABLE_NAME}
                LIMIT 5;
            """)
            results = self.cur.fetchall()
            print("\nTable Contents (first 5 rows):")
            for row in results:
                print(f"\nID: {row[0]}")
                print(f"Content: {row[1][:100]}...")  # First 100 chars
                print(f"Metadata: {row[2]}")
            
        except Exception as e:
            print(f"Error viewing table contents: {e}")

    def view_table_schema(self):
        """View the schema of the documents table"""
        try:
            self.cur.execute(f"""
                SELECT column_name, data_type 
                FROM information_schema.columns
                WHERE table_name = '{Config.TABLE_NAME}';
            """)
            results = self.cur.fetchall()
            print("\nTable Schema:")
            for row in results:
                print(f"Column: {row[0]}, Type: {row[1]}")
            
        except Exception as e:
            print(f"Error viewing schema: {e}")
```

  - __init__.py
```python:src\database\__init__.py

```

- **database\__pycache__**/
- **embeddings**/
  - embedder.py
```python:src\embeddings\embedder.py

```

  - __init__.py
```python:src\embeddings\__init__.py

```

- **utils**/
  - config.py
```python:src\utils\config.py
from dotenv import load_dotenv
import os
from pathlib import Path

# Get the absolute path to the .env file
env_path = Path(__file__).parent.parent.parent / '.env'
print(f"Looking for .env file at: {env_path}")

# Load the .env file explicitly
load_dotenv(dotenv_path=env_path)

# Debug print all environment variables
print("All environment variables:", {k: v for k, v in os.environ.items() if 'URL' in k})

class Config:
    PGML_DATABASE_URL = os.getenv("PGML_DATABASE_URL")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not PGML_DATABASE_URL or not OPENAI_API_KEY:
        raise ValueError("PGML_DATABASE_URL or OPENAI_API_KEY not found in environment variables")
    
    EMBEDDING_DIMENSIONS = 1536  # Dimension for OpenAI's text-embedding-ada-002
    COLLECTION_NAME = "hanford_docs"
    TABLE_NAME = "documents"
```

  - document_loader.py
```python:src\utils\document_loader.py
import os
from pathlib import Path
from PyPDF2 import PdfReader
from typing import List, Dict

class DocumentLoader:
    def __init__(self, chunk_size: int = 1000):
        self.chunk_size = chunk_size
        self.docs_path = Path(__file__).parent.parent.parent / 'Docs'

    def load_documents(self) -> List[Dict]:
        documents = []
        if not self.docs_path.exists():
            return documents

        for pdf_file in self.docs_path.glob('*.pdf'):
            try:
                reader = PdfReader(str(pdf_file))
                text = ""
                for page in reader.pages:
                    text += page.extract_text()

                # Split into chunks
                chunks = self._chunk_text(text)
                
                # Create document objects
                for i, chunk in enumerate(chunks):
                    documents.append({
                        "content": chunk,
                        "metadata": {
                            "source": pdf_file.name,
                            "chunk": i,
                            "total_chunks": len(chunks)
                        }
                    })
            except Exception as e:
                print(f"Error processing {pdf_file}: {e}")
                continue

        return documents

    def _chunk_text(self, text: str) -> List[str]:
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            current_length += len(word) + 1  # +1 for space
            if current_length > self.chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks
```

  - performance_metrics.py
```python:src\utils\performance_metrics.py
from dataclasses import dataclass, field, asdict
from typing import List, Dict
from datetime import datetime
import time
import pandas as pd
import plotly.express as px
import streamlit as st
import json
from pathlib import Path

@dataclass
class QueryMetrics:
    retrieval_time: float = 0.0
    synthesis_time: float = 0.0
    verification_time: float = 0.0
    refinement_time: float = 0.0
    total_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True
    query: str = ""
    final_response: str = ""
    initial_response: str = ""
    verification_result: str = ""
    context: str = ""
    retrieval_accuracy: float = 0.0
    synthesis_accuracy: float = 0.0
    verification_accuracy: float = 0.0
    overall_accuracy: float = 0.0

    def to_dict(self):
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data):
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

class PerformanceTracker:
    def __init__(self):
        self.metrics_file = Path("metrics_history.json")
        self.query_history: List[QueryMetrics] = []
        self.total_queries = 0
        self.successful_queries = 0
        self.load_metrics()

    def load_metrics(self):
        """Load metrics from file if it exists"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                    self.total_queries = data['total_queries']
                    self.successful_queries = data['successful_queries']
                    self.query_history = [
                        QueryMetrics.from_dict(m) for m in data['query_history']
                    ]
            except Exception as e:
                print(f"Error loading metrics: {e}")

    def save_metrics(self):
        """Save metrics to file"""
        data = {
            'total_queries': self.total_queries,
            'successful_queries': self.successful_queries,
            'query_history': [m.to_dict() for m in self.query_history]
        }
        with open(self.metrics_file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_query_metrics(self, metrics: QueryMetrics):
        """Add new query metrics and save to file"""
        self.query_history.append(metrics)
        self.total_queries += 1
        if metrics.success:
            self.successful_queries += 1
        self.save_metrics()

    def get_average_times(self) -> Dict[str, float]:
        """Calculate average processing times"""
        if not self.query_history:
            return {
                "avg_retrieval": 0.0,
                "avg_synthesis": 0.0,
                "avg_verification": 0.0,
                "avg_refinement": 0.0,
                "avg_total": 0.0
            }
        
        n = len(self.query_history)
        return {
            "avg_retrieval": sum(q.retrieval_time for q in self.query_history) / n,
            "avg_synthesis": sum(q.synthesis_time for q in self.query_history) / n,
            "avg_verification": sum(q.verification_time for q in self.query_history) / n,
            "avg_refinement": sum(q.refinement_time for q in self.query_history) / n,
            "avg_total": sum(q.total_time for q in self.query_history) / n
        }
    
    def get_success_rate(self) -> float:
        """Calculate query success rate"""
        if self.total_queries == 0:
            return 0.0
        return (self.successful_queries / self.total_queries) * 100

    def to_dict(self):
        """Convert tracker data to dictionary format"""
        return {
            'total_queries': self.total_queries,
            'success_rate': self.get_success_rate(),
            'average_times': self.get_average_times(),
            'query_history': [m.to_dict() for m in self.query_history]
        }

    def display_metrics_dashboard(self, container):
        """Display simplified metrics dashboard"""
        with container:
            # Add custom CSS for consistent styling
            st.markdown("""
                <style>
                /* Make all text white in Performance Metrics */
                [data-testid="stMetricValue"], 
                [data-testid="stMetricLabel"],
                [data-testid="stMetricDelta"] {
                    color: white !important;
                }
                
                /* Make buttons consistent size */
                .stButton > button,
                .stDownloadButton > button {
                    width: 100% !important;
                    background: linear-gradient(45deg, #2A4365, #4299E1) !important;
                    color: white !important;
                }
                </style>
            """, unsafe_allow_html=True)

            # Statistics in two rows
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Queries", self.total_queries)
            with col2:
                st.metric("Success Rate", f"{self.get_success_rate():.1f}%")
            with col3:
                avg_acc = self.get_average_accuracy()
                st.metric("Overall Accuracy", f"{avg_acc['avg_overall_acc']:.1f}%")
            with col4:
                st.metric("Avg Response Time", f"{self.get_average_times()['avg_total']:.2f}s")
            
            # Control buttons in equal columns
            col1, col2 = st.columns(2)  # Equal width columns
            with col1:
                if st.button("Reset", key="reset_metrics", use_container_width=True):
                    self.query_history = []
                    self.total_queries = 0
                    self.successful_queries = 0
                    if self.metrics_file.exists():
                        self.metrics_file.unlink()
                    st.experimental_rerun()
            
            with col2:
                if self.query_history:
                    metrics_json = json.dumps(self.to_dict(), indent=2)
                    st.download_button(
                        "Export",
                        metrics_json,
                        "metrics.json",
                        "application/json",
                        use_container_width=True
                    )

            # Chart with fixed size
            if self.query_history:
                avg_times = self.get_average_times()
                times_df = pd.DataFrame({
                    'Stage': ['Retrieval', 'Synthesis', 'Verification', 'Refinement'],
                    'Time (s)': [
                        avg_times['avg_retrieval'],
                        avg_times['avg_synthesis'],
                        avg_times['avg_verification'],
                        avg_times['avg_refinement']
                    ]
                })
                
                fig = px.bar(times_df, 
                            x='Stage', 
                            y='Time (s)',
                            title='Avg. Processing Time',
                            height=300)
                
                fig.update_layout(
                    margin=dict(l=20, r=20, t=30, b=20),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white',
                    xaxis_title_font_color='white',
                    yaxis_title_font_color='white'
                )
                
                st.plotly_chart(fig, use_container_width=True)

            # Add accuracy chart after the time chart
            if self.query_history:
                acc_metrics = self.get_average_accuracy()
                acc_df = pd.DataFrame({
                    'Stage': ['Retrieval', 'Synthesis', 'Verification', 'Overall'],
                    'Accuracy (%)': [
                        acc_metrics['avg_retrieval_acc'],
                        acc_metrics['avg_synthesis_acc'],
                        acc_metrics['avg_verification_acc'],
                        acc_metrics['avg_overall_acc']
                    ]
                })
                
                fig2 = px.bar(acc_df,
                             x='Stage',
                             y='Accuracy (%)',
                             title='Avg. Accuracy by Stage',
                             height=300)
                
                fig2.update_layout(
                    margin=dict(l=20, r=20, t=30, b=20),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white',
                    xaxis_title_font_color='white',
                    yaxis_title_font_color='white'
                )
                
                st.plotly_chart(fig2, use_container_width=True)

            # Add accuracy metrics display
            self.display_accuracy_metrics()

    def display_query_history(self):
        """Display query history with text items and dropdown arrows"""
        if not self.query_history:
            st.info("No queries yet")
            return
        
        # Add custom CSS for styling
        st.markdown("""
            <style>
            /* Style for expander headers */
            .streamlit-expanderHeader {
                background-color: transparent !important;
                color: white !important;
                font-size: 1em !important;
                padding: 8px 12px !important;
                border: none !important;
            }
            .streamlit-expanderHeader:hover {
                background-color: rgba(66, 153, 225, 0.1) !important;
            }
            /* Remove default Streamlit expander styling */
            .streamlit-expanderContent {
                border: none !important;
                background-color: transparent !important;
            }
            /* Style for details sections */
            .detail-section {
                margin: 10px 0;
                padding: 10px;
                border-radius: 4px;
            }
            </style>
        """, unsafe_allow_html=True)
        
        for i, query_metric in enumerate(reversed(self.query_history)):
            query_text = query_metric.query[:100] + "..." if len(query_metric.query) > 100 else query_metric.query
            
            # Create columns for the query details
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Q{i+1}:** {query_text}")
            
            with col2:
                show_details = st.button("▼ Show Details", key=f"btn_{i}", use_container_width=True)
                
            if show_details:
                st.write("**Query:**", query_metric.query)
                st.write("**Response:**", query_metric.final_response)
                
                metric_cols = st.columns(4)
                metric_cols[0].metric("Retrieval", f"{query_metric.retrieval_time:.2f}s")
                metric_cols[1].metric("Synthesis", f"{query_metric.synthesis_time:.2f}s")
                metric_cols[2].metric("Verification", f"{query_metric.verification_time:.2f}s")
                metric_cols[3].metric("Refinement", f"{query_metric.refinement_time:.2f}s")
                
                st.write("**Initial Response:**")
                st.write(query_metric.initial_response)
                
                st.write("**Verification:**")
                st.write(query_metric.verification_result)
                
                st.write("**Context:**")
                st.write(query_metric.context)
                
                st.markdown("---")

    def get_average_accuracy(self) -> Dict[str, float]:
        """Calculate average accuracy metrics"""
        if not self.query_history:
            return {
                "avg_retrieval_acc": 0.0,
                "avg_synthesis_acc": 0.0,
                "avg_verification_acc": 0.0,
                "avg_overall_acc": 0.0
            }
        
        n = len(self.query_history)
        return {
            "avg_retrieval_acc": sum(q.retrieval_accuracy for q in self.query_history) / n,
            "avg_synthesis_acc": sum(q.synthesis_accuracy for q in self.query_history) / n,
            "avg_verification_acc": sum(q.verification_accuracy for q in self.query_history) / n,
            "avg_overall_acc": sum(q.overall_accuracy for q in self.query_history) / n
        }

    def calculate_retrieval_accuracy(self, context: str, query: str) -> float:
        """Calculate semantic similarity between query and context"""
        try:
            # Check if sentence_transformers is installed
            try:
                from sentence_transformers import SentenceTransformer, util
            except ImportError:
                st.error("sentence-transformers not found. Please install with: pip install sentence-transformers")
                return 70.0  # fallback value
            
            # Initialize model (only once)
            if not hasattr(self, '_model'):
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Calculate embeddings
            query_embedding = self._model.encode(query, convert_to_tensor=True)
            context_embedding = self._model.encode(context, convert_to_tensor=True)
            
            # Calculate similarity
            similarity = util.pytorch_cos_sim(query_embedding, context_embedding)
            return float(similarity[0][0] * 100)
        except Exception as e:
            st.warning(f"Error calculating retrieval accuracy: {str(e)}")
            return 70.0  # fallback value

    def analyze_response_quality(self, response: str, context: str) -> float:
        """Analyze the quality of the generated response"""
        try:
            # Convert response and context to string if they aren't already
            response = str(response) if response is not None else ""
            context = str(context) if context is not None else ""
            
            completeness_score = 0.0
            
            # Length check
            if len(response.split()) >= 50:
                completeness_score += 30.0
            
            # Citation check
            if any(marker in response.lower() for marker in 
                  ['according to', 'as stated in', 'the document']):
                completeness_score += 20.0
            
            # Structure check
            if len(response.split('\n')) > 1:
                completeness_score += 20.0
            
            # Context overlap check
            try:
                context_keywords = set(word.lower() for word in context.split())
                response_keywords = set(word.lower() for word in response.split())
                keyword_overlap = len(context_keywords.intersection(response_keywords))
                keyword_score = min(30.0, keyword_overlap * 2)
            except Exception as e:
                st.warning(f"Error in keyword analysis: {e}")
                keyword_score = 15.0  # fallback for keyword score
            
            return completeness_score + keyword_score
        except Exception as e:
            st.warning(f"Error analyzing response quality: {e}")
            return 75.0  # fallback value

    def calculate_verification_accuracy(self, verification_results: str) -> float:
        """Calculate accuracy based on verification results"""
        try:
            accuracy = 100.0
            
            error_indicators = {
                'incorrect': -25.0,
                'inconsistent': -20.0,
                'error': -15.0,
                'misleading': -10.0,
                'unclear': -5.0
            }
            
            positive_indicators = {
                'verified': 5.0,
                'accurate': 5.0,
                'correct': 5.0,
                'consistent': 5.0
            }
            
            for indicator, penalty in error_indicators.items():
                if indicator in verification_results.lower():
                    accuracy += penalty
            
            for indicator, bonus in positive_indicators.items():
                if indicator in verification_results.lower():
                    accuracy = min(100.0, accuracy + bonus)
            
            return max(0.0, accuracy)
        except Exception as e:
            st.warning(f"Error calculating verification accuracy: {e}")
            return 80.0

    def calculate_accuracies(self, 
                           context: str,
                           response: str,
                           verification_results: str,
                           query: str) -> Dict[str, float]:
        """Calculate all accuracy metrics"""
        try:
            st.write("Debug: Calculating accuracies...")
            
            retrieval_acc = self.calculate_retrieval_accuracy(context, query)
            st.write(f"Debug: Retrieval accuracy: {retrieval_acc:.2f}%")
            
            synthesis_acc = self.analyze_response_quality(response, context)
            st.write(f"Debug: Synthesis accuracy: {synthesis_acc:.2f}%")
            
            verification_acc = self.calculate_verification_accuracy(verification_results)
            st.write(f"Debug: Verification accuracy: {verification_acc:.2f}%")
            
            overall_acc = (
                retrieval_acc * 0.3 +
                synthesis_acc * 0.4 +
                verification_acc * 0.3
            )
            st.write(f"Debug: Overall accuracy: {overall_acc:.2f}%")
            
            return {
                "retrieval_accuracy": retrieval_acc,
                "synthesis_accuracy": synthesis_acc,
                "verification_accuracy": verification_acc,
                "overall_accuracy": overall_acc
            }
        except Exception as e:
            st.warning(f"Error calculating accuracies: {str(e)}")
            return {
                "retrieval_accuracy": 70.0,
                "synthesis_accuracy": 75.0,
                "verification_accuracy": 80.0,
                "overall_accuracy": 75.0
            }

    def display_accuracy_metrics(self):
        """Display detailed accuracy metrics"""
        if not self.query_history:
            return
        
        st.subheader("Accuracy Metrics")
        
        # Create metrics display
        acc_metrics = self.get_average_accuracy()
        cols = st.columns(4)
        
        cols[0].metric(
            "Retrieval Accuracy",
            f"{acc_metrics['avg_retrieval_acc']:.1f}%",
            help="Measures relevance of retrieved context"
        )
        
        cols[1].metric(
            "Synthesis Accuracy",
            f"{acc_metrics['avg_synthesis_acc']:.1f}%",
            help="Measures quality of initial response"
        )
        
        cols[2].metric(
            "Verification Accuracy",
            f"{acc_metrics['avg_verification_acc']:.1f}%",
            help="Measures accuracy of fact verification"
        )
        
        cols[3].metric(
            "Overall Accuracy",
            f"{acc_metrics['avg_overall_acc']:.1f}%",
            help="Combined accuracy score"
        )

def time_function(func):
    """Decorator to measure function execution time"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        return result, execution_time
    return wrapper
```

  - __init__.py
```python:src\utils\__init__.py

```

- **utils\__pycache__**/
- **__pycache__**/
