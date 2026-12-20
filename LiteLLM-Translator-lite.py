# -*- coding: utf-8 -*-
#    MTUOC-Translator-LiteLLM
#    Copyright (C) 2026  Antoni Oliver
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.

import argparse
import codecs
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
import requests
import yaml


DEFAULT_SYSTEM_PROMPT = "You are a professional translator. Output only the translation without explanations."
DEFAULT_USER_PROMPT = "Translate the following text:\n{t1}"


def print_info(message1, message2=""):
    print(message1, message2)


def get_base_url(ip, port, use_https=False):
    protocol = "https" if use_https else "http"
    return f"{protocol}://{ip}:{port}"


def get_headers(api_key=None):
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def list_models(base_url, api_key=None):
    """Consulta i mostra els models actius al servidor LiteLLM."""
    url = f"{base_url}/v1/models"
    try:
        response = requests.get(url, headers=get_headers(api_key), timeout=30)
        response.raise_for_status()
        data = response.json()
        models = data.get("data", [])
        if not models:
            print_info("No s'han trobat models actius al servidor:", url)
            return
        print("Models disponibles al servidor:")
        print("------------------------------------------")
        for m in models:
            print("-", m.get("id", str(m)))
        print("------------------------------------------")
    except Exception as e:
        print_info("Error obtenint la llista de models:\n", str(e))
        sys.exit(1)


def load_yaml_config(config_path, encoding="utf-8"):
    """Carrega la configuració i prompts des d'un fitxer YAML."""
    if not config_path:
        return {}
    if not os.path.exists(config_path):
        print_info("Error: Config YAML file not found:", config_path)
        sys.exit(1)
    with codecs.open(config_path, "r", encoding=encoding) as yf:
        return yaml.safe_load(yf) or {}


def format_prompt(template, fields):
    """Substitueix {t1}, {t2}, ... a la plantilla del prompt."""
    context = {f"t{idx}": val for idx, val in enumerate(fields, start=1)}
    try:
        return template.format(**context)
    except KeyError as e:
        print_info(f"Warning: Placeholder {e} not found in TSV row with {len(fields)} columns.")
        return template


def connect():
    global urlChat, sessionLLM, request_headers
    try:
        base_url = get_base_url(config["ip"], config["port"], config["https"])
        urlChat = f"{base_url}/v1/chat/completions"
        request_headers = get_headers(config["api_key"])
        sessionLLM = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=config["batch_size"],
            pool_maxsize=config["batch_size"]
        )
        sessionLLM.mount("http://", adapter)
        sessionLLM.mount("https://", adapter)
    except Exception as e:
        print_info("Error connecting to LiteLLM:\n", str(e))
        sys.exit(1)


def translate_row(row_fields):
    global urlChat, sessionLLM, request_headers, config
    if not any(f.strip() for f in row_fields):
        return ""
    translation = ""
    try:
        messages = []
        if config["system_prompt"]:
            sys_content = format_prompt(config["system_prompt"], row_fields)
            messages.append({"role": "system", "content": sys_content})

        user_content = format_prompt(config["user_prompt"], row_fields)
        messages.append({"role": "user", "content": user_content})

        payload = {
            "model": config["model"],
            "messages": messages,
            "temperature": config["temperature"],
            "max_tokens": config["max_tokens"],
        }
        if config.get("top_p") is not None:
            payload["top_p"] = config["top_p"]
        if config.get("reasoning_effort"):
            payload["reasoning_effort"] = config["reasoning_effort"]
        if config.get("stop"):
            payload["stop"] = config["stop"]

        response = sessionLLM.post(urlChat, json=payload, headers=request_headers, timeout=180)
        response.raise_for_status()
        target = response.json()
        translation = target["choices"][0]["message"]["content"].strip()
        translation = translation.replace("\n", " ").replace("\t", " ")
    except Exception as e:
        print_info("Error retrieving translation from LiteLLM:\n", str(e))
    return translation


def translate_batch(rows_batch):
    """Tradueix un lot de files TSV en paral·lel preservant l'ordre d'entrada."""
    if not rows_batch:
        return []
    if len(rows_batch) == 1:
        return [translate_row(rows_batch[0])]

    with ThreadPoolExecutor(max_workers=len(rows_batch)) as executor:
        return list(executor.map(translate_row, rows_batch))


def parse_arguments():
    parser = argparse.ArgumentParser(
        description='MTUOC-Translator-LiteLLM: command line batch translator for LiteLLM servers with TSV and YAML support.'
    )
    parser.add_argument('--ip', dest='ip', help='IP of the LiteLLM server (default: localhost)', default=None)
    parser.add_argument('--port', dest='port', help='Port used by the LiteLLM server (default: 4000)', default=None)
    parser.add_argument('--https', dest='https', action='store_true', help='Use HTTPS instead of HTTP')
    parser.add_argument('--api-key', dest='api_key', default=None, help='API key (or set LITELLM_API_KEY env var)')
    parser.add_argument('--list-models', dest='list_models', action='store_true', help='List active models on the server and exit')

    parser.add_argument('-c', '--config', dest='config', default=None, help='Path to YAML file with prompts and parameters')
    parser.add_argument('-i', '--input', dest='input', help='The input TSV file')
    parser.add_argument('-o', '--output', dest='output', help='The output file')
    parser.add_argument('--tsv-output', dest='tsv_output', action='store_true', default=None, help='Keep input TSV columns and append the translation as a new column')
    parser.add_argument('-e', '--encoding', dest='encoding', default='utf-8', help='Character encoding (default: utf-8)')
    parser.add_argument('-b', '--batch-size', dest='batch_size', type=int, default=None, help='Concurrent requests per batch (default: 16)')

    parser.add_argument('--model', dest='model', default=None, help='Model name served by LiteLLM')
    parser.add_argument('--system-prompt', dest='system_prompt', default=None, help='System prompt template with {t1}, {t2}...')
    parser.add_argument('--user-prompt', dest='user_prompt', default=None, help='User prompt template with {t1}, {t2}...')
    parser.add_argument('--temperature', dest='temperature', type=float, default=None, help='Sampling temperature (default: 0.0)')
    parser.add_argument('--top-p', dest='top_p', type=float, default=None, help='Nucleus sampling top_p (optional)')
    parser.add_argument('--max-tokens', dest='max_tokens', type=int, default=None, help='Maximum generated tokens (default: 512)')
    parser.add_argument('--reasoning-effort', dest='reasoning_effort', choices=['low', 'medium', 'high'], default=None, help='Reasoning effort for compatible models (low, medium, high)')
    parser.add_argument('--stop', dest='stop', nargs='+', default=None, help='One or more stop sequences')
    return parser.parse_args()


def build_config(args):
    """Combina valors per defecte < fitxer YAML < arguments de línia de comandes."""
    y = load_yaml_config(args.config, args.encoding)

    def pick(key, default=None):
        cli_val = getattr(args, key, None)
        if cli_val is not None:
            return cli_val
        if key in y and y[key] is not None:
            return y[key]
        return default

    # Normalitza 'stop' perquè accepti tant string com llista des del YAML
    stop_val = pick("stop", None)
    if isinstance(stop_val, str):
        stop_val = [stop_val]

    return {
        "ip": pick("ip", "localhost"),
        "port": pick("port", "4000"),
        "https": args.https or y.get("https", False),
        "api_key": pick("api_key", os.environ.get("LITELLM_API_KEY")),
        "model": pick("model", None),
        "batch_size": pick("batch_size", 16),
        "system_prompt": pick("system_prompt", DEFAULT_SYSTEM_PROMPT),
        "user_prompt": pick("user_prompt", DEFAULT_USER_PROMPT),
        "temperature": pick("temperature", 0.0),
        "top_p": pick("top_p", None),
        "max_tokens": pick("max_tokens", 512),
        "reasoning_effort": pick("reasoning_effort", None),
        "stop": stop_val,
        "tsv_output": pick("tsv_output", False),
    }


def write_batch_output(sortida, batch_buffer, traduccions_batch, tsv_output, cont, chars):
    for row_fields, tgt_seg in zip(batch_buffer, traduccions_batch):
        cont += 1
        raw_line = "\t".join(row_fields)
        chars += len(raw_line)
        print(cont)
        print(raw_line)
        print(tgt_seg)
        print("------------------------------------------")
        if tsv_output:
            sortida.write(f"{raw_line}\t{tgt_seg}\n")
        else:
            sortida.write(f"{tgt_seg}\n")
    return cont, chars


if __name__ == "__main__":
    args = parse_arguments()
    config = build_config(args)

    if args.list_models:
        base_url = get_base_url(config["ip"], config["port"], config["https"])
        list_models(base_url, config["api_key"])
        sys.exit(0)

    if not args.input or not args.output:
        print_info("Error: -i/--input and -o/--output are required for translation.")
        sys.exit(1)

    if not config["model"]:
        print_info("Error: No model specified. Use --model or define 'model' in YAML. Run with --list-models to see available models.")
        sys.exit(1)

    connect()

    entrada = codecs.open(args.input, "r", encoding=args.encoding)
    sortida = codecs.open(args.output, "w", encoding=args.encoding)

    cont = 0
    chars = 0
    batch_buffer = []
    start_time = time.time()

    for linia in entrada:
        linia = linia.rstrip("\r\n")
        fields = linia.split("\t")
        batch_buffer.append(fields)

        if len(batch_buffer) >= config["batch_size"]:
            traduccions_batch = translate_batch(batch_buffer)
            cont, chars = write_batch_output(sortida, batch_buffer, traduccions_batch, config["tsv_output"], cont, chars)
            batch_buffer = []

    if batch_buffer:
        traduccions_batch = translate_batch(batch_buffer)
        cont, chars = write_batch_output(sortida, batch_buffer, traduccions_batch, config["tsv_output"], cont, chars)

    entrada.close()
    sortida.close()

    end_time = time.time()
    total_time = end_time - start_time

    print("TOTAL TIME:", round(total_time, 2))
    print("TOTAL SEGMENTS:", cont)
    print("TOTAL CHARS:", chars)
    ss = cont / total_time if total_time > 0 else 0
    print("SEGMENTS/SECONDS:", round(ss, 2))
    cs = chars / total_time if total_time > 0 else 0
    print("CHARS/SECONDS:", round(cs, 2))
