import os # Simplify file and directory manipulation
import json # Save the results in a JSON file

from dotenv import load_dotenv # Load environment variables from .env file

from azure.core.credentials import AzureKeyCredential # Azure credentials
from azure.ai.documentintelligence import DocumentIntelligenceClient # Azure Document Intelligence client # Document Intelligence SDK

import logging # Logging for debugging and information
from datetime import datetime # Date and time for logging


# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Function to correct text fragmentation
def corrigir_fragmentacao(texto):
    # Remove spaces and newlines from the text
    if texto is None:
        return None
    return texto.replace("\n", "").replace(" ", "")

# Loading environment variables from .env file
load_dotenv()

endpoint = os.getenv("ENDPOINT") # Azure Document Intelligence endpoint
key = os.getenv("API_KEY") # Azure Document Intelligence API key
model_id = os.getenv("MODELO_") # Custom model ID for Azure Document Intelligence
documents_folder = os.getenv("AZURE_DOCUMENTS_FOLDER") # Folder containing the documents to be analyzed


# Check if all required environment variables are set
if not all([endpoint, key, model_id, documents_folder]):
    raise ValueError("❌ Faltam variáveis de ambiente no .env!")

# Create a Document Intelligence client
client = DocumentIntelligenceClient(endpoint=endpoint, credential=AzureKeyCredential(key))

# Function to convert the result to a dictionary format
def result_to_dict(result):
    docs_list = []

    # Iterate through the documents in the result
    for doc in result.documents:
        campos = {
            key: {
                "content": field.content,
                "confidence": field.confidence
            }
            for key, field in doc.fields.items()
        }

        docs_list.append({
            "fields": campos
        })

    return {"documents": docs_list}


# Function to analyze all PDFs in the specified folder
def analyze_custom_model_for_all_pdfs():
    if not os.path.isdir(documents_folder):
        raise FileNotFoundError(f"Pasta não encontrada: {documents_folder}")

    all_results = {}

    # Check if the file is a PDF
    for filename in os.listdir(documents_folder):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(documents_folder, filename)
            logging.info(f"📄 A analisar: {filename}")

            # Check if the file is a PDF
            with open(file_path, "rb") as f:
                poller = client.begin_analyze_document(
                    model_id=model_id,
                    body=f.read(),
                    content_type="application/pdf"
                )
                result = poller.result()

            # Log the result
            for doc in result.documents:
                print(f"\n📄 Tipo de documento: {doc.doc_type}")
                for field_name, field in doc.fields.items():
                    value = field.content if field else "N/A"
                    print(f"  - {field_name}: {value}")

            # Save the result in a dictionary
            all_results[filename] = result_to_dict(result)

        
    # Save all results to a JSON file
    output_path = f"resultado_extracao_{datetime.now():%Y%m%d_%H%M%S}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Todos os resultados guardados em {output_path}")
    return output_path

# Function to get the current date and time in a specific format
if __name__ == "__main__":
    output_path = analyze_custom_model_for_all_pdfs()

    print("🚀 Análise concluída!")
    print(f"Verifique o arquivo {output_path} para os resultados.")