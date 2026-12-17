from vector_db import collection
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent


def ingest_documents():

    
       
    documents = [
    BASE_DIR / "documents" / "hr_policy.txt",
    BASE_DIR / "documents" / "office_rules.txt",
    BASE_DIR / "documents" / "company_info.txt",
    BASE_DIR / "documents" / "leave_policy.txt"
]
        
    

    for index, file_path in enumerate(documents):

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            text = file.read()

        collection.add(
            documents=[text],
            ids=[f"document_{index}"]
        )

    print("Documents added to ChromaDB successfully.")


if __name__ == "__main__":
    ingest_documents()