from pathlib import Path
from typing import List, Any
from langchain_community.document_loaders import (TextLoader, CSVLoader, PyPDFLoader, 
                                                  UnstructuredExcelLoader,
                                                  Docx2txtLoader, JSONLoader)
def load_all_documents(data_dir: str) -> List[Any]:
    """
    Load all documents from the specified directory.

    Args:
        data_dir (str): The path to the directory containing the documents.
    """
    data_path = Path(data_dir).resolve()
    print(f"Data path : {data_path}")
    documents = []

    # Load text files
    text_files = list(data_path.glob("*.txt"))
    for text_file in text_files:
        print(f"Loading text file: {text_file}")

        try:
            loader = TextLoader(str(text_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {text_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading text file {text_file}: {e}")

    # Load pdf files
    pdf_files = list(data_path.glob("*.pdf"))
    for pdf_file in pdf_files:
        print(f"Loading PDF file: {pdf_file}")

        try:
            loader = PyPDFLoader(str(pdf_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {pdf_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading PDF file {pdf_file}: {e}")

    # Load docx files
    docx_files = list(data_path.glob("*.docx"))
    for docx_file in docx_files:
        print(f"Loading DOCX file: {docx_file}")

        try:
            loader = Docx2txtLoader(str(docx_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {docx_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading DOCX file {docx_file}: {e}")

    # Load csv files
    csv_files = list(data_path.glob("*.csv"))
    for csv_file in csv_files:
        print(f"Loading CSV file: {csv_file}")

        try:
            loader = CSVLoader(str(csv_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {csv_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading CSV file {csv_file}: {e}")

    # Load json files
    json_files = list(data_path.glob("*.json"))
    for json_file in json_files:
        print(f"Loading JSON file: {json_file}")

        try:
            loader = JSONLoader(str(json_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {json_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading JSON file {json_file}: {e}")

    # Load excel files
    excel_files = list(data_path.glob("*.xlsx"))
    for excel_file in excel_files:
        print(f"Loading Excel file: {excel_file}")

        try:
            loader = UnstructuredExcelLoader(str(excel_file))
            loaded = loader.load()
            print(f"Loaded {len(loaded)} documents from {excel_file}")
            documents.extend(loaded)

        except Exception as e:
            print(f"Error loading Excel file {excel_file}: {e}")
    return documents
# Example usage
if __name__ == "__main__":
    docs = load_all_documents(r"data") # Replace with your actual data directory path
    print(f"Total documents loaded: {len(docs)}")
    print(f"Sample document: {docs[0] if docs else 'No documents loaded'}")
