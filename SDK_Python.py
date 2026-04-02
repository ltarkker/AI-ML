import os # Simplify file and directory manipulation
import json # Save the results in a JSON file
import re # Regular expressions for text processing

from dateutil import parser # Parse date strings into datetime objects
from dotenv import load_dotenv # Load environment variables from .env file

from azure.core.credentials import AzureKeyCredential # Azure credentials
from azure.ai.documentintelligence import DocumentIntelligenceClient # Azure Document Intelligence client # Document Intelligence SDK

import logging # Logging for debugging and information
from datetime import datetime # Date and time for logging
from typing import Optional # Optional type hinting for function parameters



# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

# Function to correct text fragmentation
def corrigir_fragmentacao(texto: Optional[str]) -> Optional[str]:
    if texto is None:
        return None
    return texto.replace("\n", "").strip()

def processar_vat_number(texto: str) -> Optional[str]:
    if not texto:
        return None
    
    #Remove special characters and convert to uppercase
    vat_clean = re.sub(r"[^A-Z0-9]", "", texto.upper())
    
    # Example VAT number format: PT123456789
    if len(vat_clean) == 9:
        return f"PT{vat_clean}"
    return vat_clean

def processar_desconto(texto: str) -> Optional[float]:
    # Remove percentage sign and convert to float
    try:
        return float(texto.replace("%", "").strip())
    except:
        return None
    

def processar_data(texto: Optional[str]) -> Optional[str]:
    # Process date strings into a standardized format
    if not texto:
        return None
    
    try:
        dt = parser.parse(texto, dayfirst=True, fuzzy=True)
        return dt.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        logging.warning(f"Formato de data inválido: {texto}")
        return None

# Loading environment variables from .env file
load_dotenv()

endpoint = os.getenv("ENDPOINT") # Azure Document Intelligence endpoint
key = os.getenv("API_KEY") # Azure Document Intelligence API key
model_id = os.getenv("MODELO") # Custom model ID for Azure Document Intelligence
documents_folder = os.getenv("AZURE_DOCUMENTS_FOLDER") # Folder containing the documents to be analyzed


# Check if all required environment variables are set
if not all([endpoint, key, model_id, documents_folder]):
    raise ValueError("❌ Faltam variáveis de ambiente no .env!")

# Initialize the Document Intelligence client
client = DocumentIntelligenceClient(endpoint=endpoint, credential=AzureKeyCredential(key))


# Function to convert the result to a dictionary format
def result_to_dict(result):
    docs_list = []

    # Iterate through the documents in the result
    for doc in result.documents:
        campos = {}
        
        for key, field in doc.fields.items():
            conteudo = corrigir_fragmentacao(field.content)
    
            # Aplication role for specific fields
            if "vat" in key.lower():
                conteudo = processar_vat_number(conteudo)
            elif "desconto" in key.lower():
                conteudo = processar_desconto(conteudo)
            elif "data" in key.lower():
                conteudo = processar_data(conteudo)
            elif "descrição" in key.lower() or "descricao" in key.lower():
                conteudo = " ".join(conteudo.splitlines()) if conteudo else None

            
            # Logging for high confidence fields with missing content
            if field.confidence > 0.8 and conteudo is None:
                logging.warning(
                    f"Campo '{key}' com confiança alta ({field.confidence:.0%}) "
                    f"mas conteúdo ausente. Verifique o documento."
                )

            if key.lower() in ["vat number", "desconto", "descrição"]:
                if field.confidence > 0.9 and not conteudo:
                    logging.error(f"ERRO GRAVE: Campo {key} não extraído (Confiança: {field.confidence})")
                    conteudo = "NÃO IDENTIFICADO"


            campos[key] = {
                "content": conteudo,
                "confidence": round(field.confidence, 4)
            }
        # Add the document fields to the list
        docs_list.append({
            "fields": campos
        })

    return {"documents": docs_list}


# Function to analyze all PDFs in the specified folder
def analyze_custom_model_for_all_pdfs():
    # Check if the documents folder exists
    documents_folder = os.getenv("AZURE_DOCUMENTS_FOLDER")
    
    if not os.path.isdir(documents_folder):
        raise FileNotFoundError(f"Pasta não encontrada: {documents_folder}")

    all_results = {}

    # Check if the folder contains PDF files
    for filename in os.listdir(documents_folder):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(documents_folder, filename)
            logging.info(f"Processando: {filename}")
            
            try:
                with open(file_path, "rb") as f:
                    poller = client.begin_analyze_document(
                        model_id=os.getenv("MODELO"),
                        body=f.read(),
                        content_type="application/pdf",
                        features=["ocrHighResolution"],
                        locale="pt-PT"
                    )
                    result = poller.result()
                    
                    # Logging the results
                    for doc in result.documents:
                        logging.debug(f"Tipo documento: {doc.doc_type}")
                        for name, field in doc.fields.items():
                            logging.debug(f"Campo {name}: {field.content} ({field.confidence:.0%})")
                    
                    all_results[filename] = result_to_dict(result)
                    
            except Exception as e:
                logging.error(f"Erro no arquivo {filename}: {str(e)}")
                all_results[filename] = {"error": str(e)}
    
        
    # Save all results to a JSON file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"resultado_extracao_{timestamp}.json"
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    logging.info(f"Arquivo de resultados gerado: {output_path}")
    return output_path

# Main execution block
if __name__ == "__main__":
    try:
        output_file = analyze_custom_model_for_all_pdfs()
        logging.info(f"\n🚀 Processamento finalizado com sucesso!\nArquivo: {output_file}")
    except Exception as e:
        logging.error(f"❌ Erro crítico: {str(e)}")
        raise
# End of the code snippet