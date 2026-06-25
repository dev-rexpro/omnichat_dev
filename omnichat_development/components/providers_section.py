import reflex as rx
from omnichat_development.states.settings_state import SettingsState, ModelInfo
from omnichat_development.components.settings_ui import (
    panel,
    label,
    text_input,
    primary_btn,
    secondary_btn,
    danger_btn,
)


def provider_tab(provider: dict[str, str]) -> rx.Component:
    is_active = SettingsState.selected_provider == provider["id"]
    return rx.el.button(
        provider["name"],
        on_click=lambda: SettingsState.set_selected_provider(provider["id"]),
        class_name=rx.cond(
            is_active,
            "px-3 py-1.5 text-sm font-medium rounded-md bg-gray-900 text-white whitespace-nowrap",
            "px-3 py-1.5 text-sm font-medium rounded-md text-gray-700 hover:bg-gray-100 whitespace-nowrap",
        ),
    )


def model_card(model: ModelInfo) -> rx.Component:
    is_selected = SettingsState.current_selected_model == model["id"]
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    model["name"],
                    class_name="text-sm font-medium text-gray-900 text-left",
                ),
                rx.el.p(
                    model["id"],
                    class_name="text-xs text-gray-500 font-mono mt-0.5 text-left",
                ),
                class_name="flex-1 min-w-0",
            ),
            rx.cond(
                is_selected,
                rx.icon("check", size=16, class_name="text-gray-900 shrink-0"),
                rx.fragment(),
            ),
            class_name="flex items-start gap-3 w-full",
        ),
        rx.cond(
            model["description"] != "",
            rx.el.p(
                model["description"],
                class_name="text-xs text-gray-500 mt-2 text-left line-clamp-2",
            ),
            rx.fragment(),
        ),
        on_click=lambda: SettingsState.set_selected_model(model["id"]),
        class_name=rx.cond(
            is_selected,
            "w-full p-3 rounded-md border border-gray-900 bg-gray-50 text-left transition-colors",
            "w-full p-3 rounded-md border border-gray-200 hover:border-gray-300 hover:bg-gray-50 text-left transition-colors",
        ),
    )


def fetch_status_indicator() -> rx.Component:
    return rx.match(
        SettingsState.current_fetch_status,
        (
            "loading",
            rx.el.div(
                rx.icon("loader-circle", size=14, class_name="animate-spin"),
                rx.el.span("Fetching models..."),
                class_name="flex items-center gap-2 text-xs text-gray-600",
            ),
        ),
        (
            "success",
            rx.el.div(
                rx.icon(
                    "message_circle_check", size=14, class_name="text-green-600"
                ),
                rx.el.span(
                    f"{SettingsState.current_models.length()} models loaded"
                ),
                class_name="flex items-center gap-2 text-xs text-gray-600",
            ),
        ),
        (
            "error",
            rx.el.div(
                rx.icon("circle-alert", size=14, class_name="text-red-600"),
                rx.el.span(
                    SettingsState.current_fetch_error, class_name="truncate"
                ),
                class_name="flex items-center gap-2 text-xs text-red-600 max-w-md",
            ),
        ),
        (
            "empty",
            rx.el.div(
                rx.icon("inbox", size=14, class_name="text-gray-500"),
                rx.el.span("No models returned"),
                class_name="flex items-center gap-2 text-xs text-gray-600",
            ),
        ),
        rx.fragment(),
    )


def model_list_body() -> rx.Component:
    return rx.match(
        SettingsState.current_fetch_status,
        (
            "loading",
            rx.el.div(
                rx.el.div(
                    class_name="h-16 bg-gray-100 rounded-md animate-pulse"
                ),
                rx.el.div(
                    class_name="h-16 bg-gray-100 rounded-md animate-pulse"
                ),
                rx.el.div(
                    class_name="h-16 bg-gray-100 rounded-md animate-pulse"
                ),
                class_name="flex flex-col gap-2",
            ),
        ),
        (
            "error",
            rx.el.div(
                rx.icon(
                    "circle-alert", size=24, class_name="text-red-500 mb-2"
                ),
                rx.el.p(
                    "Failed to load models",
                    class_name="text-sm font-medium text-gray-900",
                ),
                rx.el.p(
                    SettingsState.current_fetch_error,
                    class_name="text-xs text-gray-600 mt-1 max-w-md text-center",
                ),
                rx.cond(
                    SettingsState.current_models.length() > 0,
                    rx.el.p(
                        "Showing starter suggestions below.",
                        class_name="text-xs text-gray-500 mt-2",
                    ),
                    rx.fragment(),
                ),
                class_name="flex flex-col items-center justify-center py-8 border border-dashed border-red-200 rounded-md bg-red-50/30",
            ),
        ),
        rx.cond(
            SettingsState.filtered_models.length() == 0,
            rx.el.div(
                rx.icon("search-x", size=24, class_name="text-gray-400 mb-2"),
                rx.el.p(
                    rx.cond(
                        SettingsState.current_models.length() == 0,
                        "No models available yet",
                        "No models match your search",
                    ),
                    class_name="text-sm font-medium text-gray-900",
                ),
                rx.el.p(
                    rx.cond(
                        SettingsState.current_models.length() == 0,
                        "Add an API key and fetch models, or use a starter model.",
                        "Try a different search term.",
                    ),
                    class_name="text-xs text-gray-500 mt-1",
                ),
                class_name="flex flex-col items-center justify-center py-8 border border-dashed border-gray-200 rounded-md",
            ),
            rx.el.div(
                rx.foreach(
                    SettingsState.filtered_models, lambda m: model_card(m)
                ),
                class_name="flex flex-col gap-2 max-h-96 overflow-y-auto pr-1",
            ),
        ),
    )


def api_key_section() -> rx.Component:
    return rx.el.div(
        label(
            "API Key",
            "Stored locally in your browser. Never sent to our servers.",
        ),
        rx.el.div(
            rx.el.div(
                rx.cond(
                    SettingsState.current_show_key,
                    rx.el.input(
                        default_value=SettingsState.current_api_key,
                        on_change=SettingsState.set_api_key.debounce(400),
                        placeholder="Paste your API key",
                        type="text",
                        class_name="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900 font-mono",
                    ),
                    rx.el.input(
                        default_value=SettingsState.current_api_key,
                        on_change=SettingsState.set_api_key.debounce(400),
                        placeholder="Paste your API key",
                        type="password",
                        class_name="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900 font-mono",
                    ),
                ),
                class_name="flex-1",
            ),
            rx.el.button(
                rx.cond(
                    SettingsState.current_show_key,
                    rx.icon("eye-off", size=16),
                    rx.icon("eye", size=16),
                ),
                on_click=SettingsState.toggle_show_key,
                type="button",
                class_name="px-3 py-2 border border-gray-300 rounded-md hover:bg-gray-50 text-gray-700",
            ),
            rx.el.button(
                rx.icon("x", size=16),
                on_click=SettingsState.clear_api_key,
                type="button",
                class_name="px-3 py-2 border border-gray-300 rounded-md hover:bg-gray-50 text-gray-700",
            ),
            class_name="flex gap-2 items-stretch",
        ),
        rx.cond(
            (SettingsState.current_api_key != "")
            & ~SettingsState.current_show_key,
            rx.el.p(
                "Saved: ",
                rx.el.span(
                    SettingsState.current_api_key_masked, class_name="font-mono"
                ),
                class_name="text-xs text-gray-500 mt-2",
            ),
            rx.fragment(),
        ),
        rx.cond(
            SettingsState.current_provider_key_url != "",
            rx.el.a(
                "Get an API key →",
                href=SettingsState.current_provider_key_url,
                target="_blank",
                class_name="text-xs text-gray-700 hover:text-gray-900 underline mt-2 inline-block",
            ),
            rx.fragment(),
        ),
        class_name="mb-6",
    )


def base_url_section() -> rx.Component:
    return rx.el.div(
        label("Base URL", "Endpoint used for chat and model discovery."),
        rx.el.div(
            rx.cond(
                SettingsState.current_provider_url_editable,
                rx.el.input(
                    default_value=SettingsState.current_base_url,
                    on_change=SettingsState.set_base_url.debounce(400),
                    placeholder=SettingsState.current_provider_default_url,
                    class_name="flex-1 px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 font-mono focus:outline-none focus:ring-2 focus:ring-gray-900",
                ),
                rx.el.input(
                    disabled=True,
                    class_name="flex-1 px-3 py-2 text-sm bg-gray-50 border border-gray-200 rounded-md text-gray-600 font-mono",
                    default_value=SettingsState.current_base_url,
                    key=SettingsState.current_base_url,
                ),
            ),
            rx.cond(
                SettingsState.current_provider_url_editable,
                rx.el.button(
                    rx.icon("rotate-ccw", size=16),
                    on_click=SettingsState.reset_base_url,
                    type="button",
                    title="Reset to default",
                    class_name="px-3 py-2 border border-gray-300 rounded-md hover:bg-gray-50 text-gray-700",
                ),
                rx.fragment(),
            ),
            class_name="flex gap-2",
        ),
        rx.cond(
            ~SettingsState.current_provider_url_editable,
            rx.el.p(
                "This provider uses a fixed endpoint.",
                class_name="text-xs text-gray-500 mt-2",
            ),
            rx.fragment(),
        ),
        class_name="mb-6",
    )


def models_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    "Models", class_name="text-sm font-medium text-gray-900"
                ),
                rx.el.p(
                    rx.cond(
                        SettingsState.has_starter_only,
                        "Showing starter suggestions. Fetch to load all available models.",
                        "Showing fetched models. Fetch again to refresh.",
                    ),
                    class_name="text-xs text-gray-500 mt-0.5",
                ),
            ),
            fetch_status_indicator(),
            class_name="flex items-start justify-between gap-4 mb-3 flex-wrap",
        ),
        rx.el.div(
            rx.el.div(
                rx.icon(
                    "search",
                    size=16,
                    class_name="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400",
                ),
                rx.el.input(
                    default_value=SettingsState.model_search,
                    on_change=SettingsState.set_model_search.debounce(200),
                    placeholder="Search models...",
                    class_name="w-full pl-9 pr-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900",
                ),
                class_name="relative flex-1",
            ),
            rx.cond(
                SettingsState.current_provider_supports_fetch,
                primary_btn(
                    rx.cond(
                        SettingsState.current_fetch_status == "loading",
                        rx.el.div(
                            rx.icon(
                                "loader-circle",
                                size=14,
                                class_name="animate-spin",
                            ),
                            rx.el.span("Fetching"),
                            class_name="flex items-center gap-2",
                        ),
                        rx.el.div(
                            rx.icon("refresh-cw", size=14),
                            rx.el.span("Fetch models"),
                            class_name="flex items-center gap-2",
                        ),
                    ),
                    on_click=SettingsState.fetch_models,
                    disabled=SettingsState.current_fetch_status == "loading",
                ),
                secondary_btn(
                    rx.el.div(
                        rx.icon("info", size=14),
                        rx.el.span("Fetch unavailable"),
                        class_name="flex items-center gap-2",
                    ),
                    disabled=True,
                ),
            ),
            rx.cond(
                ~SettingsState.has_starter_only,
                secondary_btn(
                    rx.icon("trash-2", size=14),
                    on_click=SettingsState.clear_fetched_models,
                    title="Clear fetched models",
                ),
                rx.fragment(),
            ),
            class_name="flex gap-2 items-stretch mb-4",
        ),
        model_list_body(),
        rx.cond(
            SettingsState.current_selected_model != "",
            rx.el.div(
                rx.icon("check", size=14, class_name="text-green-600"),
                rx.el.span("Selected: ", class_name="text-gray-600"),
                rx.el.span(
                    SettingsState.current_selected_model,
                    class_name="font-mono text-gray-900",
                ),
                class_name="flex items-center gap-2 text-xs mt-3 px-3 py-2 bg-gray-50 border border-gray-200 rounded-md",
            ),
            rx.fragment(),
        ),
    )


def providers_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Inference Providers",
                class_name="text-lg font-semibold text-gray-900",
            ),
            rx.el.p(
                "Configure API keys, endpoints, and models. All credentials are stored locally in your browser.",
                class_name="text-sm text-gray-500 mt-1",
            ),
            class_name="mb-6",
        ),
        panel(
            rx.el.div(
                rx.foreach(SettingsState.provider_list, provider_tab),
                class_name="flex gap-1 p-1 bg-gray-100 rounded-lg overflow-x-auto mb-6",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.h3(
                        SettingsState.current_provider_name,
                        class_name="text-base font-semibold text-gray-900",
                    ),
                    rx.cond(
                        SettingsState.current_provider_docs_url != "",
                        rx.el.a(
                            rx.icon("external-link", size=12),
                            "Docs",
                            href=SettingsState.current_provider_docs_url,
                            target="_blank",
                            class_name="text-xs text-gray-600 hover:text-gray-900 inline-flex items-center gap-1",
                        ),
                        rx.fragment(),
                    ),
                    class_name="flex items-center justify-between mb-4",
                ),
                api_key_section(),
                base_url_section(),
                models_section(),
            ),
        ),
    )