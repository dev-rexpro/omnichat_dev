import reflex as rx
import logging
import json
import uuid
import time
import requests
from typing import TypedDict
from omnichat_development.states.settings_state import SettingsState, PROVIDER_DEFAULTS


class ChatMessage(TypedDict):
    id: str
    role: str
    content: str
    error: bool
    timestamp: int
    model: str
    provider: str


class Conversation(TypedDict):
    id: str
    title: str
    messages: list[ChatMessage]
    created_at: int
    updated_at: int
    pinned: bool
    provider: str
    model: str


def _new_conversation(
    provider: str = "openrouter", model: str = ""
) -> Conversation:
    now = int(time.time())
    return Conversation(
        id=str(uuid.uuid4()),
        title="New Chat",
        messages=[],
        created_at=now,
        updated_at=now,
        pinned=False,
        provider=provider,
        model=model,
    )


def _new_message(
    role: str,
    content: str,
    error: bool = False,
    model: str = "",
    provider: str = "",
) -> ChatMessage:
    return ChatMessage(
        id=str(uuid.uuid4()),
        role=role,
        content=content,
        error=error,
        timestamp=int(time.time()),
        model=model,
        provider=provider,
    )


def _validate_send_inputs(
    user_text: str,
    is_sending: bool,
    provider: str,
    model: str,
    api_key: str,
    base_url: str,
) -> str:
    """Pure validation helper. Returns empty string if valid, otherwise an error message.

    Kept at module level so tests can verify validation without instantiating
    Reflex state machinery or monkey-patching `get_state`.
    """
    if not user_text or not user_text.strip():
        return "Message cannot be empty."
    if is_sending:
        return "A message is already being sent."
    if not model:
        return "No model selected. Open Settings → Providers to choose one."
    if not api_key and provider != "custom":
        return f"No API key set for {provider}. Add it in Settings → Providers."
    if not base_url:
        return "No base URL configured for this provider."
    return ""


def _settings_snapshot(settings: "SettingsState") -> dict:
    """Read all settings values needed for a chat send into a plain dict.

    Centralizing this read makes it easy to validate / format requests
    without holding a reference to the live state object.
    """
    provider = settings.default_provider
    return {
        "default_provider": provider,
        "provider_keys": settings.provider_keys,
        "provider_base_urls": settings.provider_base_urls,
        "provider_models": settings.provider_models,
        "default_system_prompt": settings.default_system_prompt,
        "default_temperature": settings.default_temperature,
        "request_timeout": settings.request_timeout,
        "max_retries": settings.max_retries,
    }


def _resolve_send_params(
    settings_data: dict, conversation: Conversation
) -> dict:
    """Build the resolved provider/model/key/url for sending a message."""
    default_provider = settings_data.get("default_provider", "openrouter")
    provider = conversation.get("provider") or default_provider
    models_map = settings_data.get("provider_models", {}) or {}
    keys_map = settings_data.get("provider_keys", {}) or {}
    urls_map = settings_data.get("provider_base_urls", {}) or {}
    model = conversation.get("model") or models_map.get(provider, "")
    api_key = keys_map.get(provider, "")
    base_url = urls_map.get(provider, "") or str(
        PROVIDER_DEFAULTS.get(provider, {}).get("base_url", "")
    )
    return {
        "provider": provider,
        "model": model,
        "api_key": api_key,
        "base_url": base_url,
        "system_prompt": settings_data.get("default_system_prompt", ""),
        "temperature": _safe_float(
            settings_data.get("default_temperature", "0.7"), 0.7
        ),
        "timeout": _safe_float(
            settings_data.get("request_timeout", "60"), 60.0
        ),
        "max_retries": _safe_int(settings_data.get("max_retries", "2"), 2),
    }


def _safe_float(value: str | float | int, default: float) -> float:
    try:
        return float(value)
    except Exception:
        logging.exception("Failed to parse float")
        return default


def _safe_int(value: str | int, default: int) -> int:
    try:
        return int(value)
    except Exception:
        logging.exception("Failed to parse int")
        return default


EXAMPLE_PROMPTS: list[dict[str, str]] = [
    {
        "title": "Explain a concept",
        "prompt": "Explain how transformer attention works in plain language with a small worked example.",
        "icon": "book-open",
    },
    {
        "title": "Draft an email",
        "prompt": "Draft a polite follow-up email to a client who hasn't responded in two weeks.",
        "icon": "mail",
    },
    {
        "title": "Refactor code",
        "prompt": "Refactor this Python function for readability and add type hints:\n\ndef f(x):\n    return [i*2 for i in x if i>0]",
        "icon": "code",
    },
    {
        "title": "Brainstorm ideas",
        "prompt": "Give me five name ideas for a self-hosted, privacy-first chat client.",
        "icon": "lightbulb",
    },
]


class ChatState(rx.State):
    conversations_json: str = rx.LocalStorage(
        "[]", name="omnichat_conversations"
    )
    active_conversation_id: str = rx.LocalStorage(
        "", name="omnichat_active_conversation"
    )
    search_query: str = ""
    composer_input: str = ""
    is_sending: bool = False
    last_error: str = ""
    sidebar_open: bool = False

    def _load_conversations(self) -> list[Conversation]:
        """Parse conversations directly from the persisted JSON.

        Used by both event handlers and computed vars so behavior is
        consistent whether state is initialized via LocalStorage hydration
        or via direct kwargs (e.g. tests / programmatic init).
        """
        raw = self.conversations_json or "[]"
        try:
            data = json.loads(raw)
        except Exception:
            logging.exception("Failed to parse conversations JSON")
            return []
        if not isinstance(data, list):
            return []
        return [c for c in data if isinstance(c, dict) and c.get("id")]

    @rx.var
    def conversations(self) -> list[Conversation]:
        return self._load_conversations()

    def _save_conversations(self, convs: list[Conversation]):
        self.conversations_json = json.dumps(convs)

    @rx.var
    def filtered_conversations(self) -> list[Conversation]:
        convs = self._load_conversations()
        q = self.search_query.strip().lower()
        if q:
            convs = [c for c in convs if q in c.get("title", "").lower()]
        convs.sort(
            key=lambda c: (not c.get("pinned", False), -c.get("updated_at", 0))
        )
        return convs

    @rx.var
    def active_conversation(self) -> Conversation:
        active_id = self.active_conversation_id
        if active_id:
            for c in self._load_conversations():
                if c["id"] == active_id:
                    return c
        return Conversation(
            id="",
            title="",
            messages=[],
            created_at=0,
            updated_at=0,
            pinned=False,
            provider="",
            model="",
        )

    @rx.var
    def active_messages(self) -> list[ChatMessage]:
        return self.active_conversation["messages"]

    @rx.var
    def has_active_conversation(self) -> bool:
        return (
            self.active_conversation_id != ""
            and self.active_conversation["id"] != ""
        )

    @rx.event
    def load_conversations_from_json(self, json_str: str):
        """Explicitly load conversations from a JSON string.

        This event provides a direct, initialization-safe path for setting
        conversation data outside of LocalStorage hydration. Useful for:
        - Tests that need to seed conversation state without browser storage
        - Import flows that load persisted conversation JSON
        - Programmatic state initialization in non-browser contexts

        The UI continues to use LocalStorage for normal persistence; this
        event simply writes through to the same backing JSON var so both
        paths produce identical state.
        """
        if not isinstance(json_str, str):
            self.last_error = "Invalid conversations payload."
            return
        # Validate the JSON parses to a list of dict items with ids
        try:
            data = json.loads(json_str or "[]")
        except Exception:
            logging.exception("Failed to parse conversations JSON in event")
            self.last_error = "Invalid conversations JSON."
            return
        if not isinstance(data, list):
            self.last_error = "Conversations JSON must be a list."
            return
        cleaned: list[Conversation] = []
        for c in data:
            if not isinstance(c, dict) or not c.get("id"):
                continue
            # Fill in missing keys with sane defaults so downstream UI is safe
            cleaned.append(
                Conversation(
                    id=str(c.get("id")),
                    title=str(c.get("title", "Untitled")),
                    messages=list(c.get("messages", [])),
                    created_at=int(c.get("created_at", 0) or 0),
                    updated_at=int(c.get("updated_at", 0) or 0),
                    pinned=bool(c.get("pinned", False)),
                    provider=str(c.get("provider", "")),
                    model=str(c.get("model", "")),
                )
            )
        self.conversations_json = json.dumps(cleaned)
        # Reconcile active_conversation_id against newly loaded list
        if self.active_conversation_id and not any(
            c["id"] == self.active_conversation_id for c in cleaned
        ):
            self.active_conversation_id = cleaned[0]["id"] if cleaned else ""
        self.last_error = ""

    @rx.event
    def set_active_conversation_id(self, conv_id: str):
        """Explicit event to set the active conversation id.

        Mirrors `select_conversation` but accepts any id without asserting
        the conversation list is hydrated yet — useful during import flows
        and tests where ordering of state writes matters.
        """
        self.active_conversation_id = conv_id or ""

    @rx.event
    def set_search_query(self, v: str):
        self.search_query = v

    @rx.event
    def set_composer_input(self, v: str):
        self.composer_input = v

    @rx.event
    def toggle_sidebar(self):
        self.sidebar_open = not self.sidebar_open

    @rx.event
    def close_sidebar(self):
        self.sidebar_open = False

    @rx.event
    def use_example_prompt(self, prompt: str):
        self.composer_input = prompt
        self.last_error = ""

    @rx.event
    def submit_from_keyboard(self, should_submit: bool):
        """Keyboard submit guard.

        When the composer textarea fires a key event, this guard ensures
        we only trigger send_message when `should_submit` is true and
        the composer has non-whitespace content. Prevents accidental
        submits and keeps validation errors out of unrelated keystrokes.
        """
        if not should_submit:
            return
        if not self.composer_input.strip():
            return
        if self.is_sending:
            return
        return ChatState.send_message

    @rx.event
    async def new_conversation(self):
        settings = await self.get_state(SettingsState)
        provider = settings.default_provider
        model = settings.provider_models.get(provider, "")
        conv = _new_conversation(provider, model)
        convs = self._load_conversations()
        convs.insert(0, conv)
        self._save_conversations(convs)
        self.active_conversation_id = conv["id"]
        self.composer_input = ""
        self.last_error = ""

    @rx.event
    def select_conversation(self, conv_id: str):
        # Validate against persisted conversations to avoid stale active ids.
        convs = self._load_conversations()
        if any(c["id"] == conv_id for c in convs):
            self.active_conversation_id = conv_id
        elif convs:
            self.active_conversation_id = convs[0]["id"]
        else:
            self.active_conversation_id = ""
        self.last_error = ""

    @rx.event
    def delete_conversation(self, conv_id: str):
        convs = [c for c in self._load_conversations() if c["id"] != conv_id]
        self._save_conversations(convs)
        if self.active_conversation_id == conv_id:
            self.active_conversation_id = convs[0]["id"] if convs else ""

    @rx.event
    def toggle_pin_conversation(self, conv_id: str):
        convs = self._load_conversations()
        for c in convs:
            if c["id"] == conv_id:
                c["pinned"] = not c.get("pinned", False)
                break
        self._save_conversations(convs)

    @rx.event
    def rename_conversation(self, conv_id: str, title: str):
        convs = self._load_conversations()
        for c in convs:
            if c["id"] == conv_id:
                c["title"] = title.strip() or "Untitled"
                c["updated_at"] = int(time.time())
                break
        self._save_conversations(convs)

    @rx.event
    def clear_all_conversations(self):
        self._save_conversations([])
        self.active_conversation_id = ""
        return rx.toast("All conversations cleared.")

    def _update_conversation(
        self, conv_id: str, updater
    ) -> Conversation | None:
        convs = self._load_conversations()
        for i, c in enumerate(convs):
            if c["id"] == conv_id:
                updater(c)
                c["updated_at"] = int(time.time())
                convs[i] = c
                self._save_conversations(convs)
                return c
        return None

    @rx.event
    def validate_inputs(
        self,
        user_text: str,
        provider: str,
        model: str,
        api_key: str,
        base_url: str,
    ) -> str:
        """Validate send inputs and store result in last_error.

        Provided as a public event handler so the validation path is testable
        without needing to monkey-patch `get_state` on a Reflex state instance.
        Returns the error message (empty string on success).
        """
        err = _validate_send_inputs(
            user_text, self.is_sending, provider, model, api_key, base_url
        )
        self.last_error = err
        return err

    @rx.event(background=True)
    async def send_message(self):
        async with self:
            user_text = self.composer_input.strip()
            if not user_text:
                return
            if self.is_sending:
                return
            # Snapshot settings via the standard cross-state API
            settings = await self.get_state(SettingsState)
            settings_data = _settings_snapshot(settings)

            # ensure conversation exists
            existing = self._load_conversations()
            active_id = self.active_conversation_id
            current_conv: Conversation | None = None
            for c in existing:
                if c["id"] == active_id:
                    current_conv = c
                    break
            if current_conv is None:
                provider0 = settings_data["default_provider"]
                model0 = (settings_data["provider_models"] or {}).get(
                    provider0, ""
                )
                current_conv = _new_conversation(provider0, model0)
                existing.insert(0, current_conv)
                self._save_conversations(existing)
                self.active_conversation_id = current_conv["id"]

            conv_id = self.active_conversation_id
            params = _resolve_send_params(settings_data, current_conv)
            provider = params["provider"]
            model = params["model"]
            api_key = params["api_key"]
            base_url = params["base_url"]
            system_prompt = params["system_prompt"]
            temperature = params["temperature"]
            timeout = params["timeout"]
            max_retries = params["max_retries"]

            # Validate via shared pure helper
            err = _validate_send_inputs(
                user_text, False, provider, model, api_key, base_url
            )
            if err:
                self.last_error = err
                return

            # Append user message
            user_msg = _new_message(
                "user", user_text, model=model, provider=provider
            )
            history_messages: list[ChatMessage] = []

            def _add_user(c: Conversation):
                c["messages"].append(user_msg)
                if c["title"] == "New Chat" or not c["title"]:
                    c["title"] = (
                        user_text[:40] + ("…" if len(user_text) > 40 else "")
                    ) or "New Chat"
                c["provider"] = provider
                c["model"] = model

            self._update_conversation(conv_id, _add_user)
            history_messages = self.active_conversation["messages"][:]
            self.composer_input = ""
            self.is_sending = True
            self.last_error = ""

        # Build request payload outside the lock
        try:
            content, err = await _call_provider(
                provider=provider,
                base_url=base_url,
                api_key=api_key,
                model=model,
                messages=history_messages,
                system_prompt=system_prompt,
                temperature=temperature,
                timeout=timeout,
                max_retries=max_retries,
            )
        except Exception as e:
            logging.exception(f"Provider call failed: {e}")
            content, err = "", f"Unexpected error: {str(e)[:200]}"

        async with self:
            if err:
                err_msg = _new_message(
                    "assistant", err, error=True, model=model, provider=provider
                )
                self._update_conversation(
                    conv_id, lambda c: c["messages"].append(err_msg)
                )
                self.last_error = err
            elif not content:
                err_msg = _new_message(
                    "assistant",
                    "The provider returned an empty response. Try again or pick a different model.",
                    error=True,
                    model=model,
                    provider=provider,
                )
                self._update_conversation(
                    conv_id, lambda c: c["messages"].append(err_msg)
                )
                self.last_error = "Empty response."
            else:
                asst_msg = _new_message(
                    "assistant", content, model=model, provider=provider
                )
                self._update_conversation(
                    conv_id, lambda c: c["messages"].append(asst_msg)
                )
            self.is_sending = False

    @rx.event
    async def export_all_data(self):
        settings = await self.get_state(SettingsState)
        data = {
            "version": 1,
            "exported_at": int(time.time()),
            "conversations": self._load_conversations(),
            "settings": {
                "display_name": settings.display_name,
                "default_provider": settings.default_provider,
                "default_temperature": settings.default_temperature,
                "default_system_prompt": settings.default_system_prompt,
                "theme": settings.theme,
                "density": settings.density,
                "providers": {
                    "keys": settings.provider_keys,
                    "base_urls": settings.provider_base_urls,
                    "models": settings.provider_models,
                },
            },
        }
        return rx.download(
            data=json.dumps(data, indent=2).encode("utf-8"),
            filename="omnichat-export.json",
        )

    @rx.event
    async def import_data(self, files: list[rx.UploadFile]):
        if not files:
            return rx.toast("No file selected.")
        try:
            raw = await files[0].read()
            data = json.loads(raw.decode("utf-8"))
        except Exception as e:
            logging.exception(f"Import parse failed: {e}")
            return rx.toast("Invalid JSON file.")

        try:
            if "conversations" in data and isinstance(
                data["conversations"], list
            ):
                # Route through the explicit load event so validation and
                # active-conversation reconciliation are consistent with
                # programmatic / test-driven loads.
                self.load_conversations_from_json(
                    json.dumps(data["conversations"])
                )
            settings = await self.get_state(SettingsState)
            s = data.get("settings", {})
            if isinstance(s, dict):
                if "display_name" in s:
                    settings.display_name = str(s["display_name"])
                if "default_provider" in s:
                    settings.default_provider = str(s["default_provider"])
                if "default_temperature" in s:
                    settings.default_temperature = str(s["default_temperature"])
                if "default_system_prompt" in s:
                    settings.default_system_prompt = str(
                        s["default_system_prompt"]
                    )
                if "theme" in s:
                    settings.theme = str(s["theme"])
                if "density" in s:
                    settings.density = str(s["density"])
                providers = s.get("providers", {})
                if isinstance(providers, dict):
                    if "keys" in providers:
                        settings.provider_keys_json = json.dumps(
                            providers["keys"]
                        )
                    if "base_urls" in providers:
                        settings.provider_base_urls_json = json.dumps(
                            providers["base_urls"]
                        )
                    if "models" in providers:
                        settings.provider_models_json = json.dumps(
                            providers["models"]
                        )
        except Exception as e:
            logging.exception(f"Import apply failed: {e}")
            return rx.toast("Failed to apply imported data.")
        return rx.toast("Data imported successfully.")


def _build_openai_messages(
    history: list[ChatMessage], system_prompt: str
) -> list[dict]:
    msgs: list[dict] = []
    if system_prompt.strip():
        msgs.append({"role": "system", "content": system_prompt})
    for m in history:
        if m.get("error"):
            continue
        role = m["role"]
        if role not in ("user", "assistant", "system"):
            continue
        msgs.append({"role": role, "content": m["content"]})
    return msgs


def _build_gemini_contents(history: list[ChatMessage]) -> list[dict]:
    contents = []
    for m in history:
        if m.get("error"):
            continue
        role = "user" if m["role"] == "user" else "model"
        if m["role"] == "system":
            continue
        contents.append({"role": role, "parts": [{"text": m["content"]}]})
    return contents


def _humanize_http_error(status: int, body_text: str, provider: str) -> str:
    snippet = body_text[:300] if body_text else ""
    if status == 401:
        return f"Invalid API key for {provider} (401 Unauthorized). Check Settings → Providers."
    if status == 402:
        return f"Insufficient credits or payment required (402). {snippet}"
    if status == 403:
        return f"Access denied (403 Forbidden). Your key may lack permissions. {snippet}"
    if status == 404:
        return f"Not found (404). The model or endpoint may be unavailable. {snippet}"
    if status == 408:
        return f"Provider request timed out (408)."
    if status == 422:
        return f"Invalid request (422). {snippet}"
    if status == 429:
        return f"Rate limit exceeded (429). Wait and try again. {snippet}"
    if status in (500, 502, 503, 504):
        return f"Provider error ({status}). The upstream service is unavailable. {snippet}"
    return f"HTTP {status}: {snippet}"


async def _call_provider(
    provider: str,
    base_url: str,
    api_key: str,
    model: str,
    messages: list[ChatMessage],
    system_prompt: str,
    temperature: float,
    timeout: float,
    max_retries: int,
) -> tuple[str, str]:
    """Returns (content, error_message). One of them will be empty."""
    last_error = ""
    attempts = max(1, max_retries + 1)
    for attempt in range(attempts):
        try:
            if provider == "gemini":
                content, err = _call_gemini(
                    base_url,
                    api_key,
                    model,
                    messages,
                    system_prompt,
                    temperature,
                    timeout,
                )
            else:
                content, err = _call_openai_compatible(
                    provider,
                    base_url,
                    api_key,
                    model,
                    messages,
                    system_prompt,
                    temperature,
                    timeout,
                )
            if not err:
                return content, ""
            last_error = err
            # Retry only on transient errors
            if not any(
                s in err
                for s in (
                    "429",
                    "500",
                    "502",
                    "503",
                    "504",
                    "timed out",
                    "Connection failed",
                )
            ):
                return "", err
            time.sleep(min(2**attempt, 8))
        except Exception as e:
            logging.exception(f"Provider call exception: {e}")
            last_error = f"Unexpected error: {str(e)[:200]}"
    return "", last_error or "Request failed after retries."


def _call_openai_compatible(
    provider: str,
    base_url: str,
    api_key: str,
    model: str,
    messages: list[ChatMessage],
    system_prompt: str,
    temperature: float,
    timeout: float,
) -> tuple[str, str]:
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Content-Type": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://omnichat.local"
        headers["X-Title"] = "Omnichat"

    payload = {
        "model": model,
        "messages": _build_openai_messages(messages, system_prompt),
        "temperature": temperature,
    }
    try:
        resp = requests.post(
            url, headers=headers, json=payload, timeout=timeout
        )
    except requests.Timeout:
        logging.exception("Request timeout")
        return (
            "",
            "Request timed out. Try increasing the timeout in Advanced settings.",
        )
    except requests.ConnectionError:
        logging.exception("Connection error")
        return "", "Connection failed. Check your network and base URL."
    except Exception as e:
        logging.exception(f"Request failed: {e}")
        return "", f"Network error: {str(e)[:200]}"

    if resp.status_code != 200:
        return "", _humanize_http_error(resp.status_code, resp.text, provider)

    try:
        data = resp.json()
    except Exception:
        logging.exception("JSON parse failed")
        return "", "Provider returned invalid JSON."

    if isinstance(data, dict) and data.get("error"):
        err = data["error"]
        msg = (
            err.get("message", "Unknown provider error")
            if isinstance(err, dict)
            else str(err)
        )
        return "", f"Provider error: {msg}"

    try:
        choices = data.get("choices") or []
        if not choices:
            return "", "Provider returned no choices."
        msg = choices[0].get("message", {})
        content = msg.get("content", "")
        if isinstance(content, list):
            # Some providers return list of parts
            parts = []
            for p in content:
                if isinstance(p, dict) and "text" in p:
                    parts.append(p["text"])
            content = "".join(parts)
        return (content or "").strip(), ""
    except Exception as e:
        logging.exception(f"Parse choices failed: {e}")
        return "", f"Failed to parse response: {str(e)[:200]}"


def _call_gemini(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[ChatMessage],
    system_prompt: str,
    temperature: float,
    timeout: float,
) -> tuple[str, str]:
    url = f"{base_url.rstrip('/')}/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": _build_gemini_contents(messages),
        "generationConfig": {"temperature": temperature},
    }
    if system_prompt.strip():
        payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}

    try:
        resp = requests.post(url, json=payload, timeout=timeout)
    except requests.Timeout:
        logging.exception("Gemini timeout")
        return "", "Request timed out."
    except requests.ConnectionError:
        logging.exception("Gemini connection error")
        return "", "Connection failed. Check your network."
    except Exception as e:
        logging.exception(f"Gemini request failed: {e}")
        return "", f"Network error: {str(e)[:200]}"

    if resp.status_code != 200:
        return "", _humanize_http_error(resp.status_code, resp.text, "gemini")

    try:
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            block = data.get("promptFeedback", {}).get("blockReason", "")
            if block:
                return "", f"Gemini blocked the request: {block}"
            return "", "Gemini returned no candidates."
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return text.strip(), ""
    except Exception as e:
        logging.exception(f"Gemini parse failed: {e}")
        return "", f"Failed to parse response: {str(e)[:200]}"