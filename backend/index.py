import bs4
import requests
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
import json
import dotenv

from constants import VECTOR_STORE_PATH, EMBEDDINGS_MODEL

dotenv.load_dotenv()
embeddings = OpenAIEmbeddings(model=EMBEDDINGS_MODEL)
vector_store = InMemoryVectorStore(embeddings)



# Below is a minimal helper for demonstration purposes.
def load_web_page(url: str, bs_kwargs: dict | None = None) -> list[Document]:

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        soup = bs4.BeautifulSoup(response.text, "html.parser", **(bs_kwargs or {}))

        return [Document(page_content=soup.get_text(), metadata={"source": url})]
    except requests.RequestException as e:
        print(f"Error loading web page: {e}")
        return []


# Only keep post title, headers, and content from the full HTML.
bs4_strainer = bs4.filter.SoupStrainer(class_=("post-title", "post-header", "post-content"))
docs = load_web_page(
    "https://lilianweng.github.io/posts/2023-06-23-agent/",
    bs_kwargs={"parse_only": bs4_strainer},
)

assert len(docs) == 1, f"Expected 1 document, got {len(docs)}"
print(f"Total characters: {len(docs[0].page_content)}")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,  # chunk size (characters)
    chunk_overlap=200,  # chunk overlap (characters)
    add_start_index=True,  # track index in original document
)
all_splits = text_splitter.split_documents(docs)

print(f"Split blog post into {len(all_splits)} sub-documents.")
print(json.dumps([{"page_content": d.page_content, "metadata": d.metadata} for d in all_splits], indent=2))

document_ids = vector_store.add_documents(documents=all_splits)

print(document_ids[:3])

vector_store.dump(VECTOR_STORE_PATH)
print(f"Vector store saved to {VECTOR_STORE_PATH}")
