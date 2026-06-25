import reflex as rx
import logging
import json
import requests
from typing import TypedDict


class ModelInfo(TypedDict):
    id: str
    name: str
    description: str


PROVIDER_DEFAULTS: dict[str, dict[str, str | bool]] = {
    "openrouter": {
        "name": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "base_url_editable": False,
        "key_url": "https://openrouter.ai/keys",
        "docs_url": "https://openrouter.ai/docs",
        "supports_fetch": True,
    },
    "groq": {
        "name": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "base_url_editable": False,
        "key_url": "https://console.groq.com/keys",
        "docs_url": "https://console.groq.com/docs",
        "supports_fetch": True,
    },
    "gemini": {
        "name": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "base_url_editable": False,
        "key_url": "https://aistudio.google.com/apikey",
        "docs_url": "https://ai.google.dev/gemini-api/docs",
        "supports_fetch": True,
    },
    "huggingface": {
        "name": "Hugging Face",
        "base_url": "https://router.huggingface.co/v1",
        "base_url_editable": True,
        "key_url": "https://huggingface.co/settings/tokens",
        "docs_url": "https://huggingface.co/docs/api-inference",
        "supports_fetch": False,
    },
    "custom": {
        "name": "Custom (OpenAI-compatible)",
        "base_url": "",
        "base_url_editable": True,
        "key_url": "",
        "docs_url": "https://platform.openai.com/docs/api-reference",
        "supports_fetch": True,
    },
}


STARTER_MODELS: dict[str, list[ModelInfo]] = {
    "openrouter": [
        {
            "id": "openai/gpt-4o-mini",
            "name": "GPT-4o mini",
            "description": "Fast and affordable OpenAI model",
        },
        {
            "id": "openai/gpt-4o",
            "name": "GPT-4o",
            "description": "OpenAI flagship multimodal model",
        },
        {
            "id": "anthropic/claude-3.5-sonnet",
            "name": "Claude 3.5 Sonnet",
            "description": "Balanced Anthropic model",
        },
        {
            "id": "anthropic/claude-3.5-haiku",
            "name": "Claude 3.5 Haiku",
            "description": "Fast Anthropic model",
        },
        {
            "id": "google/gemini-2.0-flash-exp:free",
            "name": "Gemini 2.0 Flash (free)",
            "description": "Free experimental Gemini model",
        },
        {
            "id": "meta-llama/llama-3.3-70b-instruct",
            "name": "Llama 3.3 70B Instruct",
            "description": "Open Llama model",
        },
        {
            "id": "mistralai/mistral-large",
            "name": "Mistral Large",
            "description": "Mistral flagship model",
        },
        {
            "id": "deepseek/deepseek-chat",
            "name": "DeepSeek Chat",
            "description": "DeepSeek conversational model",
        },
    ],
    "groq": [
        {
            "id": "llama-3.3-70b-versatile",
            "name": "Llama 3.3 70B Versatile",
            "description": "General purpose Llama on Groq",
        },
        {
            "id": "llama-3.1-8b-instant",
            "name": "Llama 3.1 8B Instant",
            "description": "Fast small Llama model",
        },
        {
            "id": "mixtral-8x7b-32768",
            "name": "Mixtral 8x7B",
            "description": "Mistral mixture-of-experts",
        },
        {
            "id": "gemma2-9b-it",
            "name": "Gemma 2 9B IT",
            "description": "Google open model",
        },
    ],
    "gemini": [
        {
            "id": "gemini-2.0-flash",
            "name": "Gemini 2.0 Flash",
            "description": "Fast multimodal Google model",
        },
        {
            "id": "gemini-2.0-flash-lite",
            "name": "Gemini 2.0 Flash Lite",
            "description": "Lightest Gemini model",
        },
        {
            "id": "gemini-1.5-pro",
            "name": "Gemini 1.5 Pro",
            "description": "High-quality Google model",
        },
        {
            "id": "gemini-1.5-flash",
            "name": "Gemini 1.5 Flash",
            "description": "Balanced Gemini model",
        },
    ],
    "huggingface": [
        {
            "id": "meta-llama/Llama-3.3-70B-Instruct",
            "name": "Llama 3.3 70B Instruct",
            "description": "Meta Llama hosted on HF",
        },
        {
            "id": "mistralai/Mistral-7B-Instruct-v0.3",
            "name": "Mistral 7B Instruct v0.3",
            "description": "Open Mistral model",
        },
        {
            "id": "Qwen/Qwen2.5-72B-Instruct",
            "name": "Qwen 2.5 72B Instruct",
            "description": "Alibaba Qwen model",
        },
        {
            "id": "HuggingFaceH4/zephyr-7b-beta",
            "name": "Zephyr 7B Beta",
            "description": "Fine-tuned Mistral model",
        },
    ],
    "custom": [],
}


class SettingsState(rx.State):
    active_section: str = "general"

    # General
    display_name: str = rx.LocalStorage("", name="omnichat_display_name")
    default_provider: str = rx.LocalStorage(
        "openrouter", name="omnichat_default_provider"
    )
    default_temperature: str = rx.LocalStorage(
        "0.7", name="omnichat_default_temperature"
    )
    default_system_prompt: str = rx.LocalStorage(
        "You are a helpful assistant.", name="omnichat_system_prompt"
    )

    # UI
    theme: str = rx.LocalStorage("light", name="omnichat_theme")
    density: str = rx.LocalStorage("comfortable", name="omnichat_density")
    show_token_counts: bool = rx.LocalStorage(
        False, name="omnichat_show_tokens"
    )
    enter_to_send: bool = rx.LocalStorage(True, name="omnichat_enter_to_send")

    # Voice
    voice_input_enabled: bool = rx.LocalStorage(
        False, name="omnichat_voice_input"
    )
    voice_output_enabled: bool = rx.LocalStorage(
        False, name="omnichat_voice_output"
    )
    voice_language: str = rx.LocalStorage(
        "en-US", name="omnichat_voice_language"
    )

    # Conversations
    auto_title: bool = rx.LocalStorage(True, name="omnichat_auto_title")
    save_history: bool = rx.LocalStorage(True, name="omnichat_save_history")
    max_history: str = rx.LocalStorage("100", name="omnichat_max_history")

    # Advanced
    request_timeout: str = rx.LocalStorage("60", name="omnichat_timeout")
    max_retries: str = rx.LocalStorage("2", name="omnichat_retries")
    streaming: bool = rx.LocalStorage(True, name="omnichat_streaming")

    # Experimental
    experimental_tools: bool = rx.LocalStorage(False, name="omnichat_exp_tools")
    experimental_vision: bool = rx.LocalStorage(
        False, name="omnichat_exp_vision"
    )
    experimental_multi_provider: bool = rx.LocalStorage(
        False, name="omnichat_exp_multi"
    )

    # Provider settings stored as JSON
    provider_keys_json: str = rx.LocalStorage(
        "{}", name="omnichat_provider_keys"
    )
    provider_base_urls_json: str = rx.LocalStorage(
        "{}", name="omnichat_provider_urls"
    )
    provider_models_json: str = rx.LocalStorage(
        "{}", name="omnichat_provider_models"
    )
    fetched_models_json: str = rx.LocalStorage(
        "{}", name="omnichat_fetched_models"
    )

    # Provider UI state
    selected_provider: str = "openrouter"
    show_keys: dict[str, bool] = {}
    model_search: str = ""

    # Fetch state
    fetch_status: dict[
        str, str
    ] = {}  # idle | loading | success | error | empty
    fetch_error: dict[str, str] = {}

    @rx.var
    def provider_keys(self) -> dict[str, str]:
        try:
            return json.loads(self.provider_keys_json) or {}
        except Exception:
            logging.exception("Unexpected error")
            return {}

    @rx.var
    def provider_base_urls(self) -> dict[str, str]:
        try:
            return json.loads(self.provider_base_urls_json) or {}
        except Exception:
            logging.exception("Unexpected error")
            return {}

    @rx.var
    def provider_models(self) -> dict[str, str]:
        try:
            return json.loads(self.provider_models_json) or {}
        except Exception:
            logging.exception("Unexpected error")
            return {}

    @rx.var
    def fetched_models(self) -> dict[str, list[ModelInfo]]:
        try:
            return json.loads(self.fetched_models_json) or {}
        except Exception:
            logging.exception("Unexpected error")
            return {}

    @rx.var
    def current_provider_name(self) -> str:
        return str(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get("name", "")
        )

    @rx.var
    def current_provider_default_url(self) -> str:
        return str(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get(
                "base_url", ""
            )
        )

    @rx.var
    def current_provider_url_editable(self) -> bool:
        return bool(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get(
                "base_url_editable", True
            )
        )

    @rx.var
    def current_provider_supports_fetch(self) -> bool:
        return bool(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get(
                "supports_fetch", False
            )
        )

    @rx.var
    def current_provider_key_url(self) -> str:
        return str(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get("key_url", "")
        )

    @rx.var
    def current_provider_docs_url(self) -> str:
        return str(
            PROVIDER_DEFAULTS.get(self.selected_provider, {}).get(
                "docs_url", ""
            )
        )

    @rx.var
    def current_api_key(self) -> str:
        return self.provider_keys.get(self.selected_provider, "")

    @rx.var
    def current_api_key_masked(self) -> str:
        key = self.current_api_key
        if not key:
            return ""
        if len(key) <= 8:
            return "•" * len(key)
        return key[:4] + "•" * (len(key) - 8) + key[-4:]

    @rx.var
    def current_base_url(self) -> str:
        return (
            self.provider_base_urls.get(self.selected_provider, "")
            or self.current_provider_default_url
        )

    @rx.var
    def current_selected_model(self) -> str:
        return self.provider_models.get(self.selected_provider, "")

    @rx.var
    def current_show_key(self) -> bool:
        return self.show_keys.get(self.selected_provider, False)

    @rx.var
    def current_fetch_status(self) -> str:
        return self.fetch_status.get(self.selected_provider, "idle")

    @rx.var
    def current_fetch_error(self) -> str:
        return self.fetch_error.get(self.selected_provider, "")

    @rx.var
    def current_models(self) -> list[ModelInfo]:
        fetched = self.fetched_models.get(self.selected_provider, [])
        if fetched:
            return fetched
        return STARTER_MODELS.get(self.selected_provider, [])

    @rx.var
    def filtered_models(self) -> list[ModelInfo]:
        q = self.model_search.strip().lower()
        models = self.current_models
        if not q:
            return models
        return [
            m
            for m in models
            if q in m["id"].lower()
            or q in m["name"].lower()
            or q in m.get("description", "").lower()
        ]

    @rx.var
    def has_starter_only(self) -> bool:
        return (
            self.selected_provider not in self.fetched_models
            or not self.fetched_models.get(self.selected_provider)
        )

    @rx.var
    def provider_list(self) -> list[dict[str, str]]:
        return [
            {"id": pid, "name": str(d["name"])}
            for pid, d in PROVIDER_DEFAULTS.items()
        ]

    @rx.event
    def set_active_section(self, section: str):
        self.active_section = section

    @rx.event
    def set_selected_provider(self, provider: str):
        self.selected_provider = provider
        self.model_search = ""

    @rx.event
    def set_api_key(self, value: str):
        keys = self.provider_keys
        keys[self.selected_provider] = value
        self.provider_keys_json = json.dumps(keys)

    @rx.event
    def clear_api_key(self):
        keys = self.provider_keys
        keys.pop(self.selected_provider, None)
        self.provider_keys_json = json.dumps(keys)

    @rx.event
    def toggle_show_key(self):
        self.show_keys[self.selected_provider] = not self.show_keys.get(
            self.selected_provider, False
        )

    @rx.event
    def set_base_url(self, value: str):
        urls = self.provider_base_urls
        urls[self.selected_provider] = value
        self.provider_base_urls_json = json.dumps(urls)

    @rx.event
    def reset_base_url(self):
        urls = self.provider_base_urls
        urls.pop(self.selected_provider, None)
        self.provider_base_urls_json = json.dumps(urls)

    @rx.event
    def set_selected_model(self, model_id: str):
        models = self.provider_models
        models[self.selected_provider] = model_id
        self.provider_models_json = json.dumps(models)

    @rx.event
    def set_model_search(self, value: str):
        self.model_search = value

    @rx.event(background=True)
    async def fetch_models(self):
        async with self:
            provider = self.selected_provider
            api_key = self.current_api_key
            base_url = self.current_base_url
            self.fetch_status[provider] = "loading"
            self.fetch_error[provider] = ""

        if not api_key:
            async with self:
                self.fetch_status[provider] = "error"
                self.fetch_error[provider] = "API key required to fetch models."
            return

        models: list[ModelInfo] = []
        error_msg = ""
        try:
            if provider == "gemini":
                url = f"{base_url.rstrip('/')}/models?key={api_key}"
                resp = requests.get(url, timeout=20)
                if resp.status_code != 200:
                    error_msg = f"HTTP {resp.status_code}: {resp.text[:200]}"
                else:
                    data = resp.json()
                    for m in data.get("models", []):
                        mid = m.get("name", "").replace("models/", "")
                        if "generateContent" in m.get(
                            "supportedGenerationMethods", []
                        ):
                            models.append(
                                {
                                    "id": mid,
                                    "name": m.get("displayName", mid),
                                    "description": m.get("description", "")[
                                        :200
                                    ],
                                }
                            )
            else:
                # OpenAI-compatible /models endpoint (OpenRouter, Groq, Custom, HF Router)
                url = f"{base_url.rstrip('/')}/models"
                resp = requests.get(
                    url,
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=20,
                )
                if resp.status_code == 401:
                    error_msg = "Invalid API key (401 Unauthorized)."
                elif resp.status_code == 403:
                    error_msg = "Access denied (403 Forbidden)."
                elif resp.status_code != 200:
                    error_msg = f"HTTP {resp.status_code}: {resp.text[:200]}"
                else:
                    data = resp.json()
                    items = (
                        data.get("data", []) if isinstance(data, dict) else []
                    )
                    for m in items:
                        mid = m.get("id", "")
                        if not mid:
                            continue
                        models.append(
                            {
                                "id": mid,
                                "name": m.get("name", mid),
                                "description": (m.get("description") or "")[
                                    :200
                                ],
                            }
                        )
        except requests.Timeout:
            logging.exception("Unexpected error")
            error_msg = "Request timed out. Check your network or base URL."
        except requests.ConnectionError:
            logging.exception("Unexpected error")
            error_msg = "Connection failed. Check the base URL."
        except Exception as e:
            logging.exception(f"Error fetching models: {e}")
            error_msg = f"Unexpected error: {str(e)[:200]}"

        async with self:
            if error_msg:
                self.fetch_status[provider] = "error"
                self.fetch_error[provider] = error_msg
            elif not models:
                self.fetch_status[provider] = "empty"
            else:
                models.sort(key=lambda m: m["id"])
                fetched = self.fetched_models
                fetched[provider] = models
                self.fetched_models_json = json.dumps(fetched)
                self.fetch_status[provider] = "success"

    @rx.event
    def clear_fetched_models(self):
        fetched = self.fetched_models
        fetched.pop(self.selected_provider, None)
        self.fetched_models_json = json.dumps(fetched)
        self.fetch_status[self.selected_provider] = "idle"
        self.fetch_error[self.selected_provider] = ""

    @rx.event
    def reset_all_settings(self):
        self.provider_keys_json = "{}"
        self.provider_base_urls_json = "{}"
        self.provider_models_json = "{}"
        self.fetched_models_json = "{}"
        self.show_keys = {}
        self.fetch_status = {}
        self.fetch_error = {}
        self.display_name = ""
        self.default_provider = "openrouter"
        self.default_temperature = "0.7"
        self.default_system_prompt = "You are a helpful assistant."
        return rx.toast("All settings have been reset.")

    # Generic setters
    @rx.event
    def set_display_name(self, v: str):
        self.display_name = v

    @rx.event
    def set_default_provider(self, v: str):
        self.default_provider = v

    @rx.event
    def set_default_temperature(self, v: str):
        self.default_temperature = v

    @rx.event
    def set_default_system_prompt(self, v: str):
        self.default_system_prompt = v

    @rx.event
    def set_theme(self, v: str):
        self.theme = v

    @rx.event
    def set_density(self, v: str):
        self.density = v

    @rx.event
    def toggle_show_token_counts(self):
        self.show_token_counts = not self.show_token_counts

    @rx.event
    def toggle_enter_to_send(self):
        self.enter_to_send = not self.enter_to_send

    @rx.event
    def toggle_voice_input(self):
        self.voice_input_enabled = not self.voice_input_enabled

    @rx.event
    def toggle_voice_output(self):
        self.voice_output_enabled = not self.voice_output_enabled

    @rx.event
    def set_voice_language(self, v: str):
        self.voice_language = v

    @rx.event
    def toggle_auto_title(self):
        self.auto_title = not self.auto_title

    @rx.event
    def toggle_save_history(self):
        self.save_history = not self.save_history

    @rx.event
    def set_max_history(self, v: str):
        self.max_history = v

    @rx.event
    def set_request_timeout(self, v: str):
        self.request_timeout = v

    @rx.event
    def set_max_retries(self, v: str):
        self.max_retries = v

    @rx.event
    def toggle_streaming(self):
        self.streaming = not self.streaming

    @rx.event
    def toggle_exp_tools(self):
        self.experimental_tools = not self.experimental_tools

    @rx.event
    def toggle_exp_vision(self):
        self.experimental_vision = not self.experimental_vision

    @rx.event
    def toggle_exp_multi(self):
        self.experimental_multi_provider = not self.experimental_multi_provider

    @rx.event
    def export_data(self):
        data = {
            "display_name": self.display_name,
            "default_provider": self.default_provider,
            "default_temperature": self.default_temperature,
            "default_system_prompt": self.default_system_prompt,
            "providers": {
                "keys": self.provider_keys,
                "base_urls": self.provider_base_urls,
                "models": self.provider_models,
            },
        }
        return rx.download(
            data=json.dumps(data, indent=2).encode("utf-8"),
            filename="omnichat-settings.json",
        )