# 🤖 AI-ML

> Scripts Python para extração de dados de documentos PDF com Azure Document Intelligence e modelos customizados.

---

## 🚀 Sobre o Projeto

Pipeline de extração de dados a partir de documentos PDF utilizando o Azure AI Document Intelligence SDK para Python. Inclui duas versões: uma versão base para extração direta e uma versão avançada com processamento de campos específicos (VAT, datas, descontos), validação de confiança e logging detalhado.

---

## 📁 Estrutura do Repositório

```
AI-ML/
├── main.py              # Versão base — extração direta com modelo customizado
├── SDK_Python.py        # Versão avançada — processamento de campos, validação e logging
├── .gitignore
└── README.md
```

---

## ⚙️ Instalação

```bash
git clone https://github.com/ltarkker/AI-ML.git
cd AI-ML
pip install azure-ai-documentintelligence python-dotenv python-dateutil
```

---

## 🔧 Configuração

Criar ficheiro `.env` na raiz do projeto:

```env
ENDPOINT=https://<resource-name>.cognitiveservices.azure.com/
API_KEY=<azure-api-key>
MODELO_CUSTOM=<custom-model-id>
AZURE_DOCUMENTS_FOLDER=<path-to-pdfs>
```

---

## 💻 Utilização

```bash
# Versão base
python main.py

# Versão avançada
python SDK_Python.py
```

Ambos os scripts processam todos os PDFs da pasta configurada e exportam os resultados para JSON com timestamp.

---

## 🔎 Funcionalidades

| Funcionalidade | main.py | SDK_Python.py |
|---|---|---|
| Extração com modelo customizado | ✅ | ✅ |
| Correção de fragmentação de texto | ✅ | ✅ |
| Processamento de VAT numbers | — | ✅ |
| Processamento de datas | — | ✅ |
| Processamento de descontos | — | ✅ |
| Validação de confiança | — | ✅ |
| OCR alta resolução | — | ✅ |
| Locale PT-PT | — | ✅ |
| Logging detalhado | Básico | Completo |
| Export JSON com timestamp | ✅ | ✅ |

---

## 🛠️ Stack

| Componente | Tecnologia |
|---|---|
| Linguagem | Python 3 |
| OCR / Extração | Azure AI Document Intelligence |
| SDK | azure-ai-documentintelligence |
| Configuração | python-dotenv |
| Output | JSON |

---

## 📬 Contacto

**Gonçalo Lopes Fernandes**
📧 gonzalo.fernandes@cosmosomni.com
