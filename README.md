# MTUOC-Translator

[Català](#català) | [English](#english) | [Español](#español)

---

## Català

**MTUOC-Translator** és un conjunt de programes de línia de comandes en Python per traduir fitxers de text segmentats (un segment per línia o en format TSV) connectant-se a diferents servidors de traducció automàtica i models de llenguatge (LLM).

### Instal·lació

Instal·la les dependències necessàries:

```bash
pip install -r requirements.txt
```

*(El paquet `pyyaml` és necessari per a la càrrega de configuracions YAML a `LiteLLM-Translator-lite.py`.)*

### Programes inclosos

#### 1. `MTUOC-Translator-lite.py`
Tradueix fitxers de text connectant-se a servidors de traducció automàtica clàssics i neuronals.

* **Servidors compatibles (`--type`):** `MTUOC`, `Moses`, `OpenNMT`, `NMTWizard`, `ModernMT`.
* **Opcions principals:**
  * `--ip`: IP del servidor (ex. `localhost`).
  * `--port`: Port del servidor.
  * `--type`: Tipus de servidor.
  * `-i`, `--input`: Fitxer d'entrada.
  * `-o`, `--output`: Fitxer de sortida.
  * `-e`, `--encoding`: Codificació (per defecte: `utf-8`).

* **Exemple d'ús:**
```bash
python MTUOC-Translator-lite.py --ip localhost --port 8000 --type MTUOC -i entrada.txt -o sortida.txt
```

#### 2. `Ollama-Translator-lite.py`
Tradueix fitxers en paral·lel (per lots) mitjançant un servidor **Ollama** (`/api/chat`).

* **Opcions principals:**
  * `--ip`: IP del servidor Ollama (per defecte: `localhost`).
  * `--port`: Port (per defecte: `11434`).
  * `--model`: Nom del model a Ollama (per defecte: `gemma3:12b`).
  * `-b`, `--batch-size`: Nombre de segments concurrents (per defecte: `4`).
  * `--sl` / `--tl`: Llengua origen / destí per al prompt (per defecte: `English` / `Catalan`).
  * `--prompt`: Plantilla de prompt amb `{sl}`, `{tl}` i `{text}`.
  * `--prompt-file`: Ruta a un fitxer de text amb la plantilla del prompt.
  * `--temperature`: Temperatura de mostreig (per defecte: `0.0`).
  * `--max-tokens`: Màxim de tokens generats per segment (per defecte: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Exemple d'ús:**
```bash
python Ollama-Translator-lite.py --ip localhost --port 11434 --model gemma3:12b -b 4 --sl English --tl Catalan -i entrada.txt -o sortida.txt
```

#### 3. `VLLM-Translator-lite.py`
Tradueix fitxers en paral·lel (per lots) mitjançant un servidor **vLLM** compatible amb OpenAI (`/v1/chat/completions`).

* **Opcions principals:**
  * `--ip`: IP del servidor vLLM (per defecte: `localhost`).
  * `--port`: Port (per defecte: `8000`).
  * `--model`: Nom del model servit per vLLM (per defecte: `salamandraTA-7B-instruct`).
  * `-b`, `--batch-size`: Nombre de segments concurrents (per defecte: `32`).
  * `--sl` / `--tl`: Llengua origen / destí per al prompt.
  * `--prompt` / `--prompt-file`: Plantilla de prompt amb `{sl}`, `{tl}` i `{text}`.
  * `--temperature`: Temperatura de mostreig (per defecte: `0.0`).
  * `--max-tokens`: Màxim de tokens generats (per defecte: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Exemple d'ús:**
```bash
python VLLM-Translator-lite.py --ip localhost --port 8000 --model salamandraTA-7B-instruct -b 32 -i entrada.txt -o sortida.txt
```

#### 4. `LiteLLM-Translator-lite.py`
Tradueix i post-edita fitxers en format **TSV** mitjançant un servidor proxy **LiteLLM** (`/v1/models` i `/v1/chat/completions`). Admet configuració mitjançant fitxer **YAML** o línia de comandes, *placeholders* dinàmics `{t1}`, `{t2}`, ... per a les columnes del TSV, *system* i *user prompts*, i paràmetres avançats.

* **Opcions principals:**
  * `--ip`: IP del servidor LiteLLM (per defecte: `localhost`).
  * `--port`: Port (per defecte: `4000`).
  * `--https`: Utilitza HTTPS en lloc de HTTP.
  * `--api-key`: Clau API (o variable d'entorn `LITELLM_API_KEY`).
  * `--list-models`: Mostra els models actius al servidor i surt.
  * `-c`, `--config`: Ruta al fitxer YAML de configuració.
  * `--model`: Nom del model.
  * `--system-prompt` / `--user-prompt`: Prompts amb `{sl}`, `{tl}`, `{t1}`, `{t2}`, ...
  * `--temperature` / `--top-p` / `--max-tokens`.
  * `--reasoning-effort`: Esforç de raonament per a models compatibles (`low`, `medium`, `high`).
  * `--stop`: Una o més seqüències d'aturada.
  * `--tsv-output`: Conserva les columnes originals del TSV i afegeix la traducció com a última columna.
  * `-b`, `--batch-size`: Peticions concurrents per lot (per defecte: `16`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Exemples d'ús:**
```bash
# Llistar els models actius al servidor
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Executar amb fitxer de configuració YAML
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i entrada.tsv -o sortida.tsv

# Executar directament des de línia de comandes
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately from {sl} to {tl}." \
  --user-prompt "Source: {t1}\nContext: {t2}\nTranslation:" \
  -i entrada.tsv -o sortida.tsv
```

---

## English

**MTUOC-Translator** is a collection of Python command-line tools designed to translate segmented text files (one segment per line or TSV format) by connecting to various machine translation servers and Large Language Models (LLMs).

### Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

*(The `pyyaml` package is required to load YAML configuration files in `LiteLLM-Translator-lite.py`.)*

### Included Programs

#### 1. `MTUOC-Translator-lite.py`
Translates text files by connecting to classic and neural machine translation servers.

* **Supported servers (`--type`):** `MTUOC`, `Moses`, `OpenNMT`, `NMTWizard`, `ModernMT`.
* **Main options:**
  * `--ip`: Server IP address (e.g., `localhost`).
  * `--port`: Server port.
  * `--type`: Server type.
  * `-i`, `--input`: Input file.
  * `-o`, `--output`: Output file.
  * `-e`, `--encoding`: Character encoding (default: `utf-8`).

* **Usage example:**
```bash
python MTUOC-Translator-lite.py --ip localhost --port 8000 --type MTUOC -i input.txt -o output.txt
```

#### 2. `Ollama-Translator-lite.py`
Translates files in parallel (batch processing) using an **Ollama** server (`/api/chat`).

* **Main options:**
  * `--ip`: Ollama server IP (default: `localhost`).
  * `--port`: Port (default: `11434`).
  * `--model`: Model name served by Ollama (default: `gemma3:12b`).
  * `-b`, `--batch-size`: Number of concurrent segments per batch (default: `4`).
  * `--sl` / `--tl`: Source / target language names for the prompt (default: `English` / `Catalan`).
  * `--prompt`: Prompt template using `{sl}`, `{tl}`, and `{text}`.
  * `--prompt-file`: Path to a text file containing the prompt template.
  * `--temperature`: Sampling temperature (default: `0.0`).
  * `--max-tokens`: Maximum generated tokens per segment (default: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Usage example:**
```bash
python Ollama-Translator-lite.py --ip localhost --port 11434 --model gemma3:12b -b 4 --sl English --tl Catalan -i input.txt -o output.txt
```

#### 3. `VLLM-Translator-lite.py`
Translates files in parallel (batch processing) using an OpenAI-compatible **vLLM** server (`/v1/chat/completions`).

* **Main options:**
  * `--ip`: vLLM server IP (default: `localhost`).
  * `--port`: Port (default: `8000`).
  * `--model`: Model name served by vLLM (default: `salamandraTA-7B-instruct`).
  * `-b`, `--batch-size`: Number of concurrent segments per batch (default: `32`).
  * `--sl` / `--tl`: Source / target language names for the prompt.
  * `--prompt` / `--prompt-file`: Prompt template using `{sl}`, `{tl}`, and `{text}`.
  * `--temperature`: Sampling temperature (default: `0.0`).
  * `--max-tokens`: Maximum generated tokens per segment (default: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Usage example:**
```bash
python VLLM-Translator-lite.py --ip localhost --port 8000 --model salamandraTA-7B-instruct -b 32 -i input.txt -o output.txt
```

#### 4. `LiteLLM-Translator-lite.py`
Translates and post-edits **TSV** files using a **LiteLLM** proxy server (`/v1/models` and `/v1/chat/completions`). Supports **YAML** or command-line configuration, dynamic `{t1}`, `{t2}`, ... placeholders for TSV columns, *system* and *user prompts*, and advanced LLM parameters.

* **Main options:**
  * `--ip`: LiteLLM server IP (default: `localhost`).
  * `--port`: Port (default: `4000`).
  * `--https`: Use HTTPS instead of HTTP.
  * `--api-key`: API key (or `LITELLM_API_KEY` environment variable).
  * `--list-models`: Lists active models on the server and exits.
  * `-c`, `--config`: Path to YAML configuration file.
  * `--model`: Model name.
  * `--system-prompt` / `--user-prompt`: Prompt templates with `{sl}`, `{tl}`, `{t1}`, `{t2}`, ...
  * `--temperature` / `--top-p` / `--max-tokens`.
  * `--reasoning-effort`: Reasoning effort for compatible models (`low`, `medium`, `high`).
  * `--stop`: One or more stop sequences.
  * `--tsv-output`: Keeps original TSV columns and appends the translation as the last column.
  * `-b`, `--batch-size`: Concurrent requests per batch (default: `16`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Usage examples:**
```bash
# List active models on the server
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Run using a YAML configuration file
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i input.tsv -o output.tsv

# Run directly from the command line
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately from {sl} to {tl}." \
  --user-prompt "Source: {t1}\nContext: {t2}\nTranslation:" \
  -i input.tsv -o output.tsv
```

---

## Español

**MTUOC-Translator** es un conjunto de programas de línea de comandos en Python para traducir archivos de texto segmentados (un segmento por línea o en formato TSV) conectándose a diferentes servidores de traducción automática y modelos de lenguaje (LLM).

### Instalación

Instala las dependencias necesarias:

```bash
pip install -r requirements.txt
```

*(El paquete `pyyaml` es necesario para cargar archivos de configuración YAML en `LiteLLM-Translator-lite.py`.)*

### Programas incluidos

#### 1. `MTUOC-Translator-lite.py`
Traduce archivos de texto conectándose a servidores de traducción automática clásicos y neuronales.

* **Servidores compatibles (`--type`):** `MTUOC`, `Moses`, `OpenNMT`, `NMTWizard`, `ModernMT`.
* **Opciones principales:**
  * `--ip`: IP del servidor (ej. `localhost`).
  * `--port`: Puerto del servidor.
  * `--type`: Tipo de servidor.
  * `-i`, `--input`: Archivo de entrada.
  * `-o`, `--output`: Archivo de salida.
  * `-e`, `--encoding`: Codificación de caracteres (por defecto: `utf-8`).

* **Ejemplo de uso:**
```bash
python MTUOC-Translator-lite.py --ip localhost --port 8000 --type MTUOC -i entrada.txt -o salida.txt
```

#### 2. `Ollama-Translator-lite.py`
Traduce archivos en paralelo (por lotes) mediante un servidor **Ollama** (`/api/chat`).

* **Opciones principales:**
  * `--ip`: IP del servidor Ollama (por defecto: `localhost`).
  * `--port`: Puerto (por defecto: `11434`).
  * `--model`: Nombre del modelo en Ollama (por defecto: `gemma3:12b`).
  * `-b`, `--batch-size`: Número de segmentos concurrentes (por defecto: `4`).
  * `--sl` / `--tl`: Idioma origen / destino para el prompt (por defecto: `English` / `Catalan`).
  * `--prompt`: Plantilla de prompt con `{sl}`, `{tl}` y `{text}`.
  * `--prompt-file`: Ruta a un archivo de texto con la plantilla del prompt.
  * `--temperature`: Temperatura de muestreo (por defecto: `0.0`).
  * `--max-tokens`: Máximo de tokens generados por segmento (por defecto: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Ejemplo de uso:**
```bash
python Ollama-Translator-lite.py --ip localhost --port 11434 --model gemma3:12b -b 4 --sl English --tl Catalan -i entrada.txt -o salida.txt
```

#### 3. `VLLM-Translator-lite.py`
Traduce archivos en paralelo (por lotes) mediante un servidor **vLLM** compatible con OpenAI (`/v1/chat/completions`).

* **Opciones principales:**
  * `--ip`: IP del servidor vLLM (por defecto: `localhost`).
  * `--port`: Puerto (por defecto: `8000`).
  * `--model`: Nombre del modelo servido por vLLM (por defecto: `salamandraTA-7B-instruct`).
  * `-b`, `--batch-size`: Número de segmentos concurrentes (por defecto: `32`).
  * `--sl` / `--tl`: Idioma origen / destino para el prompt.
  * `--prompt` / `--prompt-file`: Plantilla de prompt con `{sl}`, `{tl}` y `{text}`.
  * `--temperature`: Temperatura de muestreo (por defecto: `0.0`).
  * `--max-tokens`: Máximo de tokens generados (por defecto: `512`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Ejemplo de uso:**
```bash
python VLLM-Translator-lite.py --ip localhost --port 8000 --model salamandraTA-7B-instruct -b 32 -i entrada.txt -o salida.txt
```

#### 4. `LiteLLM-Translator-lite.py`
Traduce y post-edita archivos en formato **TSV** mediante un servidor proxy **LiteLLM** (`/v1/models` y `/v1/chat/completions`). Admite configuración mediante archivo **YAML** o línea de comandos, *placeholders* dinámicos `{t1}`, `{t2}`, ... para las columnas del TSV, *system* y *user prompts*, y parámetros avanzados.

* **Opciones principales:**
  * `--ip`: IP del servidor LiteLLM (por defecto: `localhost`).
  * `--port`: Puerto (por defecto: `4000`).
  * `--https`: Utiliza HTTPS en lugar de HTTP.
  * `--api-key`: Clave API (o variable de entorno `LITELLM_API_KEY`).
  * `--list-models`: Muestra los modelos activos en el servidor y sale.
  * `-c`, `--config`: Ruta al archivo YAML de configuración.
  * `--model`: Nombre del modelo.
  * `--system-prompt` / `--user-prompt`: Prompts con `{sl}`, `{tl}`, `{t1}`, `{t2}`, ...
  * `--temperature` / `--top-p` / `--max-tokens`.
  * `--reasoning-effort`: Esfuerzo de razonamiento para modelos compatibles (`low`, `medium`, `high`).
  * `--stop`: Una o más secuencias de parada.
  * `--tsv-output`: Conserva las columnas originales del TSV y añade la traducción como última columna.
  * `-b`, `--batch-size`: Peticiones concurrentes por lote (por defecto: `16`).
  * `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

* **Ejemplos de uso:**
```bash
# Listar los modelos activos en el servidor
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Ejecutar con archivo de configuración YAML
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i entrada.tsv -o salida.tsv

# Ejecutar directamente desde línea de comandos
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately from {sl} to {tl}." \
  --user-prompt "Source: {t1}\nContext: {t2}\nTranslation:" \
  -i entrada.tsv -o salida.tsv
```
