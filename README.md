# MTUOC-Translator

[Català](#català) | [English](#english) | [Español](#español)

## Català

**MTUOC-Translator** és un conjunt de programes de línia de comandes en Python per traduir fitxers de text segmentats (un segment per línia o en format TSV) connectant-se a diferents servidors de traducció automàtica i models de llenguatge (LLM).

### Instal·lació

Instal·la les dependències necessàries:

```bash
pip install -r requirements.txt
```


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

Tradueix i post-edita fitxers en format **TSV** (valors separats per tabulacions) mitjançant un servidor proxy **LiteLLM** (`/v1/models` i `/v1/chat/completions`). Admet configuració mitjançant fitxer **YAML** o línia de comandes, *system* i *user prompts*, i paràmetres avançats.

##### Com funcionen els *placeholders* amb el TSV

En aquest programa **no** s'utilitzen variables fixes com `{sl}` o `{tl}`: els únics *placeholders* disponibles són **`{t1}`, `{t2}`, `{t3}`, ...**, que es corresponen directament amb les columnes de cada línia de l'arxiu TSV d'entrada (separades per tabulador `\t`):

* `{t1}` → Primera columna del TSV.
* `{t2}` → Segona columna del TSV.
* `{t3}` → Tercera columna del TSV.
* `{tN}` → *N*-ena columna del TSV.

Això permet una flexibilitat total: si la llengua origen o destí són fixes, les pots escriure directament al text del prompt. Si són **variables** (per exemple, un TSV multilingüe), només cal posar-les com a columnes addicionals de l'arxiu TSV (p. ex. `{t1}` = llengua origen, `{t2}` = llengua destí, `{t3}` = segment a traduir, `{t4}` = traducció automàtica prèvia).

##### Exemple d'arxiu TSV d'entrada (`entrada.tsv`)

Cada camp està separat per un tabulador (`\t`). En aquest exemple de post-edició multilingüe:
* Columna 1 (`{t1}`): Text original.
* Columna 2 (`{t2}`): Traducció automàtica prèvia.
* Columna 3 (`{t3}`): Llengua origen.
* Columna 4 (`{t4}`): Llengua destí.

```tsv
The quick brown fox jumps over the lazy dog.	La guineu marró ràpida salta sobre el gos mandrós.	English	Catalan
Please make sure to back up your files before updating the system.	Por favor asegúrate de hacer copia de seguridad antes de actualizar.	English	Spanish
Artificial intelligence is transforming the way translators work.	La intel·ligència artificial està transformant la forma en què els traductors treballen.	English	Catalan
```

##### Exemple de fitxer de configuració YAML (`config_postedit.yaml`)

```yaml
ip: localhost
port: 4000
model: salamandraTA-7B-instruct
batch_size: 16
temperature: 0.0
max_tokens: 512
reasoning_effort: low
stop:
  - "###"
  - "\n\n"
tsv_output: true

system_prompt: >
  Ets un traductor i post-editor professional.
  Retorna únicament la traducció final en {t4}, sense comentaris addicionals.

user_prompt: |
  Text original ({t3}): {t1}
  Traducció automàtica prèvia ({t4}): {t2}
  Millora la traducció al {t4} tenint en compte el text original:
```

*(Si actives `tsv_output: true`, l'arxiu de sortida conservarà les 4 columnes originals i hi afegirà la traducció post-editada com a 5a columna.)*

##### Opcions principals

* `--ip`: IP del servidor LiteLLM (per defecte: `localhost`).
* `--port`: Port (per defecte: `4000`).
* `--https`: Utilitza HTTPS en lloc de HTTP.
* `--api-key`: Clau API (o variable d'entorn `LITELLM_API_KEY`).
* `--list-models`: Mostra els models actius al servidor i surt.
* `-c`, `--config`: Ruta al fitxer YAML de configuració.
* `--model`: Nom del model.
* `--system-prompt` / `--user-prompt`: Prompts amb `{t1}`, `{t2}`, `{t3}`, ...
* `--temperature` / `--top-p` / `--max-tokens`.
* `--reasoning-effort`: Esforç de raonament per a models compatibles (`low`, `medium`, `high`).
* `--stop`: Una o més seqüències d'aturada.
* `--tsv-output`: Conserva les columnes originals del TSV i afegeix la traducció com a última columna.
* `-b`, `--batch-size`: Peticions concurrents per lot (per defecte: `16`).
* `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

##### Exemples d'ús

```bash
# Llistar els models actius al servidor
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Executar amb fitxer de configuració YAML
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i entrada.tsv -o sortida.tsv

# Executar directament des de línia de comandes
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately into {t4}. Output only the translation." \
  --user-prompt "Source ({t3}): {t1}\nDraft ({t4}): {t2}\nFinal translation:" \
  -i entrada.tsv -o sortida.tsv
```

## English

**MTUOC-Translator** is a collection of Python command-line tools designed to translate segmented text files (one segment per line or TSV format) by connecting to various machine translation servers and Large Language Models (LLMs).

### Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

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

Translates and post-edits **TSV** (tab-separated values) files using a **LiteLLM** proxy server (`/v1/models` and `/v1/chat/completions`). Supports **YAML** or command-line configuration, *system* and *user prompts*, and advanced LLM parameters.

##### How Placeholders Work with TSV

This program does **not** use fixed `{sl}` or `{tl}` variables: the only available placeholders are **`{t1}`, `{t2}`, `{t3}`, ...**, which map directly to the columns of each row in the input TSV file (separated by a tab `\t`):

* `{t1}` → First column of the TSV.
* `{t2}` → Second column of the TSV.
* `{t3}` → Third column of the TSV.
* `{tN}` → *N*-th column of the TSV.

This provides complete flexibility: if the source or target languages are fixed, simply write them directly into the prompt text. If they are **variable** (e.g., a multilingual TSV), just include them as additional columns in your input TSV file.

##### Example Input TSV (`input.tsv`)

Each field is separated by a tab (`\t`). In this multilingual post-editing example:
* Column 1 (`{t1}`): Source text.
* Column 2 (`{t2}`): Previous machine translation draft.
* Column 3 (`{t3}`): Source language.
* Column 4 (`{t4}`): Target language.

```tsv
The quick brown fox jumps over the lazy dog.	La guineu marró ràpida salta sobre el gos mandrós.	English	Catalan
Please make sure to back up your files before updating the system.	Por favor asegúrate de hacer copia de seguridad antes de actualizar.	English	Spanish
Artificial intelligence is transforming the way translators work.	La intel·ligència artificial està transformant la forma en què els traductors treballen.	English	Catalan
```

##### Example YAML Configuration (`config_postedit.yaml`)

```yaml
ip: localhost
port: 4000
model: salamandraTA-7B-instruct
batch_size: 16
temperature: 0.0
max_tokens: 512
reasoning_effort: low
stop:
  - "###"
  - "\n\n"
tsv_output: true

system_prompt: >
  You are a professional translator and post-editor.
  Output only the final translation in {t4}, with no additional comments.

user_prompt: |
  Source text ({t3}): {t1}
  Previous MT draft ({t4}): {t2}
  Improve the translation in {t4} based on the source text:
```

*(With `tsv_output: true`, the output file keeps the 4 original columns and appends the post-edited translation as the 5th column.)*

##### Main Options

* `--ip`: LiteLLM server IP (default: `localhost`).
* `--port`: Port (default: `4000`).
* `--https`: Use HTTPS instead of HTTP.
* `--api-key`: API key (or `LITELLM_API_KEY` environment variable).
* `--list-models`: Lists active models on the server and exits.
* `-c`, `--config`: Path to YAML configuration file.
* `--model`: Model name.
* `--system-prompt` / `--user-prompt`: Prompt templates with `{t1}`, `{t2}`, `{t3}`, ...
* `--temperature` / `--top-p` / `--max-tokens`.
* `--reasoning-effort`: Reasoning effort for compatible models (`low`, `medium`, `high`).
* `--stop`: One or more stop sequences.
* `--tsv-output`: Keeps original TSV columns and appends the translation as the last column.
* `-b`, `--batch-size`: Concurrent requests per batch (default: `16`).
* `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

##### Usage Examples

```bash
# List active models on the server
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Run using a YAML configuration file
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i input.tsv -o output.tsv

# Run directly from the command line
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately into {t4}. Output only the translation." \
  --user-prompt "Source ({t3}): {t1}\nDraft ({t4}): {t2}\nFinal translation:" \
  -i input.tsv -o output.tsv
```

## Español

**MTUOC-Translator** es un conjunto de programas de línea de comandos en Python para traducir archivos de texto segmentados (un segmento por línea o en formato TSV) conectándose a diferentes servidores de traducción automática y modelos de lenguaje (LLM).

### Instalación

Instala las dependencias necesarias:

```bash
pip install -r requirements.txt
```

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

Traduce y post-edita archivos en formato **TSV** (valores separados por tabulaciones) mediante un servidor proxy **LiteLLM** (`/v1/models` y `/v1/chat/completions`). Admite configuración mediante archivo **YAML** o línea de comandos, *system* y *user prompts*, y parámetros avanzados.

##### Cómo funcionan los *placeholders* con el TSV

En este programa **no** se utilizan variables fijas como `{sl}` o `{tl}`: los únicos *placeholders* disponibles son **`{t1}`, `{t2}`, `{t3}`, ...**, que corresponden directamente a las columnas de cada fila del archivo TSV de entrada (separadas por tabulador `\t`):

* `{t1}` → Primera columna del TSV.
* `{t2}` → Segunda columna del TSV.
* `{t3}` → Tercera columna del TSV.
* `{tN}` → *N*-ésima columna del TSV.

Esto ofrece flexibilidad total: si el idioma de origen o destino son fijos, puedes escribirlos directamente en el texto del prompt. Si son **variables** (por ejemplo, un TSV multilingüe), basta con incluirlos como columnas adicionales del archivo TSV.

##### Ejemplo de archivo TSV de entrada (`entrada.tsv`)

Cada campo está separado por un tabulador (`\t`). En este ejemplo de post-edición multilingüe:
* Columna 1 (`{t1}`): Texto original.
* Columna 2 (`{t2}`): Traducción automática previa.
* Columna 3 (`{t3}`): Idioma de origen.
* Columna 4 (`{t4}`): Idioma de destino.

```tsv
The quick brown fox jumps over the lazy dog.	La guineu marró ràpida salta sobre el gos mandrós.	English	Catalan
Please make sure to back up your files before updating the system.	Por favor asegúrate de hacer copia de seguridad antes de actualizar.	English	Spanish
Artificial intelligence is transforming the way translators work.	La intel·ligència artificial està transformant la forma en què els traductors treballen.	English	Catalan
```

##### Ejemplo de archivo de configuración YAML (`config_postedit.yaml`)

```yaml
ip: localhost
port: 4000
model: salamandraTA-7B-instruct
batch_size: 16
temperature: 0.0
max_tokens: 512
reasoning_effort: low
stop:
  - "###"
  - "\n\n"
tsv_output: true

system_prompt: >
  Eres un traductor y post-editor profesional.
  Devuelve únicamente la traducción final en {t4}, sin comentarios adicionales.

user_prompt: |
  Texto original ({t3}): {t1}
  Traducción automática previa ({t4}): {t2}
  Mejora la traducción al {t4} teniendo en cuenta el texto original:
```

*(Con `tsv_output: true`, el archivo de salida conservará las 4 columnas originales y añadirá la traducción post-editada como 5.ª columna.)*

##### Opciones principales

* `--ip`: IP del servidor LiteLLM (por defecto: `localhost`).
* `--port`: Puerto (por defecto: `4000`).
* `--https`: Utiliza HTTPS en lugar de HTTP.
* `--api-key`: Clave API (o variable de entorno `LITELLM_API_KEY`).
* `--list-models`: Muestra los modelos activos en el servidor y sale.
* `-c`, `--config`: Ruta al archivo YAML de configuración.
* `--model`: Nombre del modelo.
* `--system-prompt` / `--user-prompt`: Prompts con `{t1}`, `{t2}`, `{t3}`, ...
* `--temperature` / `--top-p` / `--max-tokens`.
* `--reasoning-effort`: Esfuerzo de razonamiento para modelos compatibles (`low`, `medium`, `high`).
* `--stop`: Una o más secuencias de parada.
* `--tsv-output`: Conserva las columnas originales del TSV y añade la traducción como última columna.
* `-b`, `--batch-size`: Peticiones concurrentes por lote (por defecto: `16`).
* `-i`, `--input` / `-o`, `--output` / `-e`, `--encoding`.

##### Ejemplos de uso

```bash
# Listar los modelos activos en el servidor
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --list-models

# Ejecutar con archivo de configuración YAML
python LiteLLM-Translator-lite.py -c config_postedit.yaml -i entrada.tsv -o salida.tsv

# Ejecutar directamente desde línea de comandos
python LiteLLM-Translator-lite.py --ip localhost --port 4000 --model gpt-5-mini \
  --reasoning-effort low --stop "###" --tsv-output \
  --system-prompt "Translate accurately into {t4}. Output only the translation." \
  --user-prompt "Source ({t3}): {t1}\nDraft ({t4}): {t2}\nFinal translation:" \
  -i entrada.tsv -o salida.tsv
```
