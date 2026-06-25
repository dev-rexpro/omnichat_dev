import reflex as rx
from omnichat_development.states.settings_state import SettingsState
from omnichat_development.components.settings_ui import (
    panel,
    label,
    text_input,
    primary_btn,
    secondary_btn,
    danger_btn,
    toggle_row,
    select_field,
)


def general_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "General", class_name="text-lg font-semibold text-gray-900"
            ),
            rx.el.p(
                "Basic preferences and chat defaults.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                label(
                    "Display name", "Used in conversation history and exports."
                ),
                text_input(
                    SettingsState.display_name,
                    SettingsState.set_display_name,
                    "Your name",
                ),
                class_name="mb-5",
            ),
            rx.el.div(
                label("Default provider"),
                select_field(
                    SettingsState.default_provider,
                    SettingsState.set_default_provider,
                    [
                        ("openrouter", "OpenRouter"),
                        ("groq", "Groq"),
                        ("gemini", "Google Gemini"),
                        ("huggingface", "Hugging Face"),
                        ("custom", "Custom"),
                    ],
                ),
                class_name="mb-5",
            ),
            rx.el.div(
                label(
                    "Default temperature",
                    "0.0 (deterministic) to 2.0 (creative).",
                ),
                text_input(
                    SettingsState.default_temperature,
                    SettingsState.set_default_temperature,
                    "0.7",
                ),
                class_name="mb-5",
            ),
            rx.el.div(
                label("Default system prompt"),
                rx.el.textarea(
                    default_value=SettingsState.default_system_prompt,
                    on_change=SettingsState.set_default_system_prompt.debounce(
                        500
                    ),
                    placeholder="You are a helpful assistant.",
                    rows=4,
                    class_name="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900 resize-y",
                ),
            ),
        ),
    )


def ui_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Interface", class_name="text-lg font-semibold text-gray-900"
            ),
            rx.el.p(
                "Customize the chat appearance and behavior.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                label("Theme"),
                select_field(
                    SettingsState.theme,
                    SettingsState.set_theme,
                    [
                        ("light", "Light"),
                        ("dark", "Dark"),
                        ("system", "System"),
                    ],
                ),
                class_name="mb-5",
            ),
            rx.el.div(
                label("Density"),
                select_field(
                    SettingsState.density,
                    SettingsState.set_density,
                    [
                        ("compact", "Compact"),
                        ("comfortable", "Comfortable"),
                        ("spacious", "Spacious"),
                    ],
                ),
                class_name="mb-3",
            ),
            toggle_row(
                "Show token counts",
                "Display estimated token usage on every message.",
                SettingsState.show_token_counts,
                SettingsState.toggle_show_token_counts,
            ),
            toggle_row(
                "Press Enter to send",
                "Use Shift+Enter for new lines.",
                SettingsState.enter_to_send,
                SettingsState.toggle_enter_to_send,
            ),
        ),
    )


def voice_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2("Voice", class_name="text-lg font-semibold text-gray-900"),
            rx.el.p(
                "Voice input and output preferences.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            toggle_row(
                "Voice input",
                "Use your microphone to dictate messages.",
                SettingsState.voice_input_enabled,
                SettingsState.toggle_voice_input,
            ),
            toggle_row(
                "Voice output",
                "Read assistant replies aloud.",
                SettingsState.voice_output_enabled,
                SettingsState.toggle_voice_output,
            ),
            rx.el.div(
                label(
                    "Voice language",
                    "Locale used for speech recognition and synthesis.",
                ),
                select_field(
                    SettingsState.voice_language,
                    SettingsState.set_voice_language,
                    [
                        ("en-US", "English (US)"),
                        ("en-GB", "English (UK)"),
                        ("es-ES", "Spanish (Spain)"),
                        ("fr-FR", "French"),
                        ("de-DE", "German"),
                        ("it-IT", "Italian"),
                        ("ja-JP", "Japanese"),
                        ("zh-CN", "Chinese (Simplified)"),
                    ],
                ),
                class_name="mt-5",
            ),
        ),
    )


def conversations_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Conversations",
                class_name="text-lg font-semibold text-gray-900",
            ),
            rx.el.p(
                "Manage how chats are saved and titled.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            toggle_row(
                "Auto-generate titles",
                "Use the model to summarize chats into a title.",
                SettingsState.auto_title,
                SettingsState.toggle_auto_title,
            ),
            toggle_row(
                "Save chat history",
                "Keep conversations in local storage between sessions.",
                SettingsState.save_history,
                SettingsState.toggle_save_history,
            ),
            rx.el.div(
                label(
                    "Maximum conversations",
                    "Older conversations beyond this limit will be removed.",
                ),
                text_input(
                    SettingsState.max_history,
                    SettingsState.set_max_history,
                    "100",
                ),
                class_name="mt-5",
            ),
        ),
    )


def data_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2("Data", class_name="text-lg font-semibold text-gray-900"),
            rx.el.p(
                "Import, export, and reset your data.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                rx.el.div(
                    rx.el.p(
                        "Export settings",
                        class_name="text-sm font-medium text-gray-900",
                    ),
                    rx.el.p(
                        "Download your provider configuration and preferences as JSON. API keys are included — keep this file private.",
                        class_name="text-xs text-gray-500 mt-1",
                    ),
                    class_name="flex-1",
                ),
                primary_btn(
                    rx.el.div(
                        rx.icon("download", size=14),
                        rx.el.span("Export"),
                        class_name="flex items-center gap-2",
                    ),
                    on_click=SettingsState.export_data,
                ),
                class_name="flex items-center gap-4 py-3 border-b border-gray-100",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.p(
                        "Reset all settings",
                        class_name="text-sm font-medium text-gray-900",
                    ),
                    rx.el.p(
                        "Remove all stored API keys, models, and preferences. This cannot be undone.",
                        class_name="text-xs text-gray-500 mt-1",
                    ),
                    class_name="flex-1",
                ),
                danger_btn(
                    rx.el.div(
                        rx.icon("trash-2", size=14),
                        rx.el.span("Reset"),
                        class_name="flex items-center gap-2",
                    ),
                    on_click=SettingsState.reset_all_settings,
                ),
                class_name="flex items-center gap-4 py-3",
            ),
        ),
    )


def advanced_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Advanced", class_name="text-lg font-semibold text-gray-900"
            ),
            rx.el.p(
                "Network and request behavior.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                label("Request timeout (seconds)"),
                text_input(
                    SettingsState.request_timeout,
                    SettingsState.set_request_timeout,
                    "60",
                ),
                class_name="mb-5",
            ),
            rx.el.div(
                label("Max retries"),
                text_input(
                    SettingsState.max_retries,
                    SettingsState.set_max_retries,
                    "2",
                ),
                class_name="mb-3",
            ),
            toggle_row(
                "Streaming responses",
                "Stream tokens as they're generated.",
                SettingsState.streaming,
                SettingsState.toggle_streaming,
            ),
        ),
    )


def experimental_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Experimental", class_name="text-lg font-semibold text-gray-900"
            ),
            rx.el.p(
                "Features in development. May change or break.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                rx.icon("flask-conical", size=14, class_name="text-amber-600"),
                rx.el.span(
                    "These features are unstable.",
                    class_name="text-xs text-amber-800",
                ),
                class_name="flex items-center gap-2 px-3 py-2 bg-amber-50 border border-amber-200 rounded-md mb-4",
            ),
            toggle_row(
                "Tool calling",
                "Allow models to invoke tools and functions.",
                SettingsState.experimental_tools,
                SettingsState.toggle_exp_tools,
            ),
            toggle_row(
                "Vision input",
                "Attach images to messages for vision-capable models.",
                SettingsState.experimental_vision,
                SettingsState.toggle_exp_vision,
            ),
            toggle_row(
                "Multi-provider routing",
                "Compare responses from multiple providers in parallel.",
                SettingsState.experimental_multi_provider,
                SettingsState.toggle_exp_multi,
            ),
        ),
    )