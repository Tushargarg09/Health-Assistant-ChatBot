<p align="center">
<picture>
  <source media="(max-width: 600px)" srcset="docs/health-assistant/header-small.png">
  <img src="docs/health-assistant/header.png" width="100%" alt="Health Assistant — AI Medical Report Analyzer">
</picture>
</p><p align="center">
  <a href="docs/health-assistant/sample-report.pdf"><strong>Sample PDF</strong></a> ·
  <a href="#quick-start">Setup</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#faq">FAQ</a>
</p>Health Assistant finds test results across multiple PDFs. Ask for a test by name to see its value, unit and the reference range printed in the report.
<p align="center">
<picture>
  <source media="(max-width: 600px)" srcset="docs/health-assistant/example-small.png">
  <img src="docs/health-assistant/example.png" width="100%" alt="Fictional example. The question “What is my hemoglobin level?” matches the hemoglobin row in report DEMO-042. The result is 13.4 g/dL and the printed range is 12.0–16.0 g/dL.">
</picture>
</p>Try asking “What is my vitamin D level?” The [sample PDF](docs/health-assistant/sample-report.pdf) has no vitamin D result. The expected reply is “Information not found in report.”

Quick start
You’ll need Python 3.11, Git and a Gemini API key. Use fictional reports only. Google receives extracted text and questions, and the app keeps a local search index.

1. Clone the project
git clone https://github.com/Tushargarg09/Health-Assistant.git
cd Health-Assistant
2. Choose your operating system and start the app
<details>
<summary><strong>Windows · PowerShell</strong></summary>py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_App.py
</details><details>
<summary><strong>macOS · Linux</strong></summary>python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_App.py
</details>3. Try the sample
1. Open the local URL Streamlit prints, usually localhost:8501. Enter your API key in the password field.
2. In the sidebar, upload [sample-report.pdf](docs/health-assistant/sample-report.pdf) from the docs/health-assistant folder. Click Submit & Process and wait for Done.
3. Type What is my hemoglobin level? and click Ask Question. Look for 13.4 g/dL in the reply.
You can ask more questions about the same files. When you change the selection, click Submit & Process again to replace the previous index.
How it works
The Streamlit app uses retrieval-augmented generation (RAG). LangChain splits the reports into passages. For each question, FAISS finds relevant passages and Gemini uses them to write the answer.
<p align="center">
<picture>
  <source media="(max-width: 600px)" srcset="docs/health-assistant/flow-small.png">
  <img src="docs/health-assistant/flow.png" width="100%" alt="The app embeds PDF passages and the question. FAISS searches the indexed passages and Gemini uses the matches to answer the question.">
</picture>
</p><details>
<summary><strong>Explore the tools and model settings</strong></summary>Component	Role
Streamlit	Handles file uploads, the API key field and questions.
PyPDF2	Reads selectable text from PDF pages.
LangChain	Splits text into chunks of up to 2,000 characters, with up to 200 characters of overlap.
gemini-embedding-001	Converts both the passages and the question into vectors so they can be compared.
FAISS	Stores the vectors locally and finds the closest matches.
gemini-3.5-flash-lite	Receives the question and matched text. The prompt asks for a concise answer using only those passages.
</details>FAQ
<details>
<summary><strong>Why did the app miss a value I can see?</strong></summary>“Information not found” describes what the model found in the retrieved text. Search can miss a relevant page. Check the original report, try the exact test name and confirm that you processed the right files. If the PDF is an image-only scan, run optical character recognition (OCR) first.
</details><details>
<summary><strong>What if Streamlit won’t start or Gemini times out?</strong></summary>
Run the commands under Quick start from the project folder. They use the virtual environment’s Python directly, even if your terminal cannot find pip or streamlit. If Gemini returns a 504 timeout, wait briefly and retry the sample question.
</details><details>
<summary><strong>Where does the report text go?</strong></summary>
Google receives the text for embedding and the question with matching passages for answer generation. The local faiss_index/ folder contains searchable report data and persists after the app closes. The folder is shared across sessions, so run the demo locally for one user at a time. Only load indexes you created yourself.

Keep API keys, private PDFs, faiss_index/, .env, .streamlit/secrets.toml and .venv/ out of Git. Review the Gemini API terms before use.
</details><p align="center">
  <strong>For educational use with fictional data only.</strong><br>
  <sub>Check answers against the source PDF. Do not use this demo for diagnosis or treatment.</sub>
</p>