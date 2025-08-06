
import os
import streamlit as st
import time

# Basic Streamlit config
st.set_page_config(page_title="Mock RAG Demo", layout="wide")

st.title("📘 Groundwater Intelligence Retrieval (Local Demo)")

# Docs folder where PDFs are stored
docs_path = os.path.join(os.path.dirname(__file__), "..", "Docs")
os.makedirs(docs_path, exist_ok=True)

# Left Sidebar: Document management
with st.sidebar:
    st.header("📄 Chapters")
    uploaded_files = st.file_uploader("Upload PDF files", type="pdf", accept_multiple_files=True)
    if uploaded_files:
        for file in uploaded_files:
            with open(os.path.join(docs_path, file.name), "wb") as f:
                f.write(file.getbuffer())
        st.success("✅ Files uploaded successfully!")

    if os.path.exists(docs_path):
        files = [f for f in os.listdir(docs_path) if f.endswith(".pdf")]
        if files:
            st.write("**Available PDFs:**")
            for f in files:
                st.markdown(f"- {f}")
        else:
            st.info("No PDF files in the Docs folder.")

# Process Button
if st.button("📥 Process & Embed All Chapters (Mock)"):
    with st.spinner("Processing documents..."):
        time.sleep(2)  # Simulated delay
        st.success("✅ Documents processed and embedded (mocked)")

# Main Query Interface
st.header("🔎 Query Your Documents")

query = st.text_area("Enter your query below:", height=100)

if st.button("Generate Answer"):
    if not query.strip():
        st.warning("Please enter a query.")
    else:
        with st.spinner("Generating response (mock)..."):
            time.sleep(2)  # Simulate time delay
            context = "This is some mock context extracted from your documents."
            response = f"🤖 Mock Answer: Based on the query '{query}', here is a dummy response using the mock context."

            st.subheader("🧠 Mocked Context")
            st.write(context)

            st.subheader("💡 Generated Response")
            st.write(response)

        with st.expander("ℹ️ Mock Performance"):
            st.metric("Retrieval Time", "0.5s")
            st.metric("Response Time", "1.2s")
            st.metric("Total Time", "1.7s")
