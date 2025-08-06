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