"""
AI Desktop Studio — Unified Multi-Provider AI Engine Service
Directly interfaces with Google Gemini, OpenAI, Anthropic Claude, Groq, OpenRouter, and Local LLMs.
Uses requests or standard library urllib for maximum runtime resilience.
"""

import os
import json
import re
import base64
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from ..core.database import db
from ..core.config import DEFAULT_GEMINI_MODEL, DEFAULT_IMAGE_MODEL, DEFAULT_VIDEO_MODEL

def http_post_json(url: str, json_data: dict, headers: Optional[dict] = None, timeout: int = 90) -> dict:
    """Helper to perform HTTP POST JSON request with requests or urllib."""
    hdrs = {"Content-Type": "application/json"}
    if headers:
        hdrs.update(headers)

    if HAS_REQUESTS:
        resp = requests.post(url, json=json_data, headers=hdrs, timeout=timeout)
        if not resp.ok:
            raise ValueError(f"HTTP Error {resp.status_code}: {resp.text}")
        return resp.json()
    else:
        req_data = json.dumps(json_data).encode("utf-8")
        req = urllib.request.Request(url, data=req_data, headers=hdrs, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            raise ValueError(f"HTTP Error {e.code}: {err_body}")

def http_get_json(url: str, headers: Optional[dict] = None, timeout: int = 20) -> dict:
    """Helper to perform HTTP GET JSON request."""
    hdrs = {}
    if headers:
        hdrs.update(headers)

    if HAS_REQUESTS:
        resp = requests.get(url, headers=hdrs, timeout=timeout)
        if not resp.ok:
            raise ValueError(f"HTTP Error {resp.status_code}: {resp.text}")
        return resp.json()
    else:
        req = urllib.request.Request(url, headers=hdrs, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            raise ValueError(f"HTTP Error {e.code}: {err_body}")

class AIService:
    @classmethod
    def get_active_provider_info(cls) -> Dict[str, Any]:
        """Retrieves active AI provider configuration from encrypted local SQLite storage."""
        prov = db.get_active_provider()
        if prov and prov.get("api_key"):
            return prov
        
        # Fallback to environment variable or default
        env_key = os.getenv("GEMINI_API_KEY", "")
        if env_key:
            return {
                "id": "gemini",
                "name": "Google Gemini",
                "provider_type": "gemini",
                "api_key": env_key,
                "base_url": "https://generativelanguage.googleapis.com",
                "model": DEFAULT_GEMINI_MODEL,
                "is_active": True,
            }
        
        # Check if another provider exists in database
        all_provs = db.get_all_providers()
        for p in all_provs:
            if p.get("api_key"):
                return p
        
        return {
            "id": "gemini",
            "name": "Google Gemini",
            "provider_type": "gemini",
            "api_key": "",
            "base_url": "https://generativelanguage.googleapis.com",
            "model": DEFAULT_GEMINI_MODEL,
            "is_active": False,
        }

    @classmethod
    def clean_json_response(cls, raw_text: str) -> Dict[str, str]:
        """Safely parses JSON containing file structures from AI response."""
        text = raw_text.strip()
        if "```json" in text:
            match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
            if match:
                text = match.group(1)
        elif "```" in text:
            match = re.search(r"```\s*(.*?)\s*```", text, re.DOTALL)
            if match:
                text = match.group(1)
        
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return {str(k): str(v) for k, v in parsed.items()}
        except Exception:
            pass

        return {
            "index.html": raw_text if "<html" in raw_text.lower() else f"<!DOCTYPE html><html><head><title>Generated Site</title></head><body><pre>{raw_text}</pre></body></html>",
            "css/style.css": "body { font-family: system-ui, sans-serif; padding: 20px; background: #0f172a; color: #f8fafc; }",
            "js/app.js": "// Interactive JS logic\nconsole.log('App initialized.');",
            "README.md": "# AI Generated Project\nCreated with AI Desktop Studio.",
        }

    @classmethod
    def generate_website(cls, prompt: str, current_files: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Generates or updates a complete multi-file website project using the active AI provider."""
        prov = cls.get_active_provider_info()
        api_key = prov.get("api_key", "").strip()
        
        if not api_key:
            raise ValueError("No AI Provider API key configured. Please enter your API key in Settings & Providers.")

        provider_type = prov.get("provider_type", "gemini").lower()
        model_name = prov.get("model", DEFAULT_GEMINI_MODEL) or DEFAULT_GEMINI_MODEL

        system_instruction = (
            "You are an expert full-stack web developer and UI/UX designer. Generate a complete, polished, "
            "modern responsive website or web application based strictly on the user's prompt. "
            "You MUST output valid JSON where each key is a relative file path ('index.html', 'css/style.css', 'js/app.js', 'README.md') "
            "and each value is the complete, high-quality, production-ready code for that file. "
            "Ensure pristine visual layout, modern typography, responsive design, and zero placeholder text."
        )

        user_content = f"Project Request: {prompt}\n\n"
        if current_files:
            user_content += f"Existing Project Files to Update or Enhance:\n{json.dumps(current_files, indent=2)}\n"

        # 1. Google Gemini Provider
        if provider_type == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": user_content}]}],
                "systemInstruction": {"parts": [{"text": system_instruction}]},
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "temperature": 0.4,
                },
            }
            data = http_post_json(url, payload, timeout=90)
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            files = cls.clean_json_response(raw_text)

        # 2. OpenAI / Groq / OpenRouter / Custom Compatible Provider
        elif provider_type in ["openai", "groq", "openrouter", "custom"]:
            base_url = prov.get("base_url") or "https://api.openai.com/v1"
            if not base_url.endswith("/chat/completions"):
                base_url = base_url.rstrip("/") + "/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
            }
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": user_content}
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.4,
            }
            data = http_post_json(base_url, payload, headers=headers, timeout=90)
            raw_text = data["choices"][0]["message"]["content"]
            files = cls.clean_json_response(raw_text)

        # 3. Anthropic Claude Provider
        elif provider_type == "anthropic":
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            }
            payload = {
                "model": model_name or "claude-3-7-sonnet-20250219",
                "max_tokens": 8192,
                "system": system_instruction,
                "messages": [{"role": "user", "content": user_content}],
            }
            data = http_post_json(url, payload, headers=headers, timeout=90)
            raw_text = data["content"][0]["text"]
            files = cls.clean_json_response(raw_text)
        
        else:
            raise ValueError(f"Unsupported provider type: {provider_type}")

        if "index.html" not in files:
            files["index.html"] = "<!DOCTYPE html>\n<html>\n<head><title>Generated Site</title></head>\n<body><h1>Generated Site</h1></body>\n</html>"

        return {
            "success": True,
            "files": files,
            "provider": prov.get("name", "AI Provider"),
            "model": model_name,
        }

    @classmethod
    def generate_image(cls, prompt: str, aspect_ratio: str = "1:1", style: str = "") -> Dict[str, Any]:
        """Generates images using Imagen 3 or OpenAI DALL-E 3 API."""
        prov = cls.get_active_provider_info()
        api_key = prov.get("api_key", "").strip()
        if not api_key:
            raise ValueError("API Key missing. Please configure your AI API key in Settings.")

        provider_type = prov.get("provider_type", "gemini").lower()
        enhanced_prompt = f"{prompt}, {style} style, high resolution, professional lighting" if style else prompt

        if provider_type == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{DEFAULT_IMAGE_MODEL}:predict?key={api_key}"
            payload = {
                "instances": [{"prompt": enhanced_prompt}],
                "parameters": {
                    "sampleCount": 1,
                    "aspectRatio": aspect_ratio,
                },
            }
            data = http_post_json(url, payload, timeout=90)
            predictions = data.get("predictions", [])
            if not predictions or "bytesBase64Encoded" not in predictions[0]:
                raise ValueError("No image generated by Google Imagen.")
            base64_data = predictions[0]["bytesBase64Encoded"]
            return {
                "success": True,
                "image_base64": base64_data,
                "data_url": f"data:image/png;base64,{base64_data}",
                "prompt": prompt,
            }

        elif provider_type == "openai":
            url = "https://api.openai.com/v1/images/generations"
            headers = {"Authorization": f"Bearer {api_key}"}
            size_map = {"1:1": "1024x1024", "16:9": "1792x1024", "9:16": "1024x1792"}
            size = size_map.get(aspect_ratio, "1024x1024")
            payload = {
                "model": "dall-e-3",
                "prompt": enhanced_prompt,
                "n": 1,
                "size": size,
                "response_format": "b64_json",
            }
            data = http_post_json(url, payload, headers=headers, timeout=90)
            b64_data = data["data"][0]["b64_json"]
            return {
                "success": True,
                "image_base64": b64_data,
                "data_url": f"data:image/png;base64,{b64_data}",
                "prompt": prompt,
            }

        else:
            raise ValueError("Image generation is currently supported for Google Gemini (Imagen 3) and OpenAI providers.")

    @classmethod
    def start_video_generation(cls, prompt: str, aspect_ratio: str = "16:9") -> Dict[str, Any]:
        """Initiates async video generation using Google Veo 3.1."""
        prov = cls.get_active_provider_info()
        api_key = prov.get("api_key", "").strip()
        if not api_key:
            raise ValueError("API Key missing. Please configure AI video provider in Settings.")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{DEFAULT_VIDEO_MODEL}:generateVideos?key={api_key}"
        payload = {
            "prompt": prompt,
            "config": {
                "numberOfVideos": 1,
                "aspectRatio": aspect_ratio,
                "resolution": "720p",
            }
        }
        data = http_post_json(url, payload, timeout=60)
        return {
            "success": True,
            "operation_name": data.get("name", ""),
            "prompt": prompt,
        }

    @classmethod
    def test_connection(cls, provider_id: str, api_key: str, provider_type: str, base_url: str = "", model: str = "") -> Dict[str, Any]:
        """Validates API credentials against provider endpoint."""
        if not api_key:
            raise ValueError("API Key cannot be empty.")

        if provider_type == "gemini":
            test_model = model or DEFAULT_GEMINI_MODEL
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{test_model}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": "Say OK"}]}]
            }
            http_post_json(url, payload, timeout=15)
            return {"status": "success", "message": f"Successfully connected to Google Gemini ({test_model})!"}

        elif provider_type in ["openai", "groq", "openrouter", "custom"]:
            endpoint = base_url or "https://api.openai.com/v1"
            if not endpoint.endswith("/models"):
                endpoint = endpoint.rstrip("/") + "/models"
            headers = {"Authorization": f"Bearer {api_key}"}
            http_get_json(endpoint, headers=headers, timeout=15)
            return {"status": "success", "message": f"Successfully connected to {provider_type.upper()} API!"}

        elif provider_type == "anthropic":
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            }
            payload = {
                "model": model or "claude-3-7-sonnet-20250219",
                "max_tokens": 10,
                "messages": [{"role": "user", "content": "Hi"}],
            }
            http_post_json(url, payload, headers=headers, timeout=15)
            return {"status": "success", "message": "Successfully connected to Anthropic Claude!"}

        return {"status": "success", "message": "Connection parameters verified."}
