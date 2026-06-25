import reflex as rx
from omnichat_development.states.chat_state import (
    ChatState,
    Conversation,
    ChatMessage,
    EXAMPLE_PROMPTS,
)
from omnichat_development.states.settings_state import SettingsState
from omnichat_development.components.settings_ui import button


def conversation_item(conv: Conversation) -> rx.Component:
    is_active = ChatState.active_conversation_id == conv["id"]
    
    icon_element = rx.cond(
        conv["pinned"],
        rx.icon("pin", class_name="text-gray-500 shrink-0 size-4"),
        rx.icon("message-square", class_name="text-gray-400 shrink-0 size-4"),
    )

    return rx.el.div(
        # SOLUSI ERROR: Memisahkan tombol aktif dan non-aktif menggunakan rx.cond
        rx.cond(
            is_active,
            button(
                icon_element,
                rx.el.span(conv["title"], class_name="truncate flex-1 text-left"),
                on_click=lambda: ChatState.select_conversation(conv["id"]),
                variant="secondary",
                class_name="w-full px-3 py-2 text-sm font-medium justify-start bg-gray-100 text-gray-900",
            ),
            button(
                icon_element,
                rx.el.span(conv["title"], class_name="truncate flex-1 text-left"),
                on_click=lambda: ChatState.select_conversation(conv["id"]),
                variant="ghost",
                class_name="w-full px-3 py-2 text-sm justify-start text-gray-700 hover:bg-gray-50",
            )
        ),
        rx.el.div(
            button(
                rx.icon("pin"),
                on_click=lambda: ChatState.toggle_pin_conversation(conv["id"]),
                title="Pin",
                variant="ghost",
                size="icon-sm",
                class_name="text-gray-500 hover:bg-gray-200",
            ),
            button(
                rx.icon("trash-2"),
                on_click=lambda: ChatState.delete_conversation(conv["id"]),
                title="Delete",
                variant="destructive",
                size="icon-sm",
                class_name="dark:bg-transparent",
            ),
            class_name="hidden group-hover:flex items-center gap-0.5 absolute right-2 top-1/2 -translate-y-1/2 bg-white border border-gray-200 rounded-md shadow-sm z-10",
        ),
        class_name="relative group",
    )


def chat_sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.el.a(
                    rx.icon("zap", class_name="text-gray-900 size-4"),
                    rx.el.span(
                        "Omnichat",
                        class_name="text-sm font-semibold text-gray-900",
                    ),
                    href="/",
                    class_name="flex items-center gap-2 px-3 py-2",
                ),
                button(
                    rx.icon("x"),
                    on_click=ChatState.close_sidebar,
                    aria_label="Close sidebar",
                    variant="ghost",
                    size="icon-sm",
                    class_name="md:hidden mr-2 text-gray-500 focus:ring-2 focus:ring-gray-900",
                ),
                class_name="flex items-center justify-between",
            ),
            button(
                rx.icon("plus"),
                rx.el.span("New chat"),
                on_click=ChatState.new_conversation,
                aria_label="Start a new conversation",
                variant="default",
                class_name="mt-2 mx-3 w-[calc(100%-24px)] justify-center font-medium focus:ring-2 focus:ring-gray-900 focus:ring-offset-2",
            ),
            rx.el.div(
                rx.icon(
                    "search",
                    class_name="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 size-4",
                ),
                rx.el.input(
                    placeholder="Search chats...",
                    default_value=ChatState.search_query,
                    on_change=ChatState.set_search_query.debounce(200),
                    aria_label="Search conversations",
                    class_name="w-full pl-8 pr-3 py-1.5 text-sm bg-white border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-900",
                ),
                class_name="relative mx-3 mt-3",
            ),
            class_name="border-b border-gray-200 pb-3",
        ),
        rx.el.div(
            rx.cond(
                ChatState.filtered_conversations.length() == 0,
                rx.el.div(
                    rx.icon(
                        "message-square",
                        class_name="text-gray-300 mb-2 size-5",
                    ),
                    rx.el.p(
                        "No conversations yet",
                        class_name="text-xs text-gray-500",
                    ),
                    class_name="flex flex-col items-center justify-center py-8",
                ),
                rx.foreach(ChatState.filtered_conversations, conversation_item),
            ),
            class_name="flex-1 overflow-y-auto px-2 py-2 flex flex-col gap-0.5",
        ),
        rx.el.div(
            rx.el.a(
                rx.icon("settings", class_name="size-4"),
                rx.el.span("Settings"),
                href="/settings",
                class_name="flex items-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-md",
            ),
            button(
                rx.icon("download"),
                rx.el.span("Export"),
                on_click=ChatState.export_all_data,
                variant="ghost",
                class_name="px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 w-full justify-start font-normal",
            ),
            rx.upload.root(
                rx.el.div(
                    rx.icon("upload", class_name="size-4"),
                    rx.el.span("Import"),
                    class_name="flex items-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-md cursor-pointer",
                ),
                id="import_upload",
                accept={"application/json": [".json"]},
                multiple=False,
                on_drop=ChatState.import_data(
                    rx.upload_files(upload_id="import_upload")
                ),
                class_name="w-full",
            ),
            class_name="border-t border-gray-200 p-2 flex flex-col gap-0.5",
        ),
        class_name=rx.cond(
            ChatState.sidebar_open,
            "fixed inset-y-0 left-0 z-40 w-72 shrink-0 border-r border-gray-200 bg-white h-screen flex flex-col md:static md:flex",
            "hidden md:flex w-72 shrink-0 border-r border-gray-200 bg-white h-screen md:flex-col",
        ),
    )


def mobile_overlay() -> rx.Component:
    return rx.cond(
        ChatState.sidebar_open,
        rx.el.div(
            on_click=ChatState.close_sidebar,
            class_name="md:hidden fixed inset-0 bg-black/40 z-30",
        ),
        rx.fragment(),
    )


def message_bubble(msg: ChatMessage) -> rx.Component:
    is_user = msg["role"] == "user"
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.cond(
                    is_user,
                    rx.el.div(
                        "You",
                        class_name="text-xs font-medium text-gray-500 mb-1",
                    ),
                    rx.el.div(
                        rx.cond(
                            msg["error"],
                            rx.el.span("Error", class_name="text-red-600"),
                            rx.el.span(msg["model"], class_name="font-mono"),
                        ),
                        class_name="text-xs font-medium text-gray-500 mb-1",
                    ),
                ),
                
                # --- PERBAIKAN RENDER MARKDOWN DI SINI ---
                rx.cond(
                    is_user | msg["error"],
                    rx.el.div(
                        msg["content"],
                        class_name=rx.cond(
                            msg["error"],
                            "text-sm text-red-700 whitespace-pre-wrap leading-relaxed",
                            "text-sm text-gray-900 whitespace-pre-wrap leading-relaxed",
                        ),
                    ),
                    rx.el.div(
                        # --- PERBAIKAN MATEMATIKA DI SINI ---
                        rx.markdown(
                            msg["content"]
                            .replace(r"\[", "$$")
                            .replace(r"\]", "$$")
                            .replace(r"\(", "$")
                            .replace(r"\)", "$"),
                            use_math=True,
                            use_katex=True,
                            # --- TAMBAHKAN COMPONENT MAP INI UNTUK STYLE TABEL ---
                            component_map={
                                "table": lambda c: rx.el.table(c, class_name="w-full text-sm text-left border-collapse border border-gray-300 my-4 rounded-md overflow-hidden"),
                                "thead": lambda c: rx.el.thead(c, class_name="bg-gray-100"),
                                "tr": lambda c: rx.el.tr(c, class_name="border-b border-gray-200 hover:bg-gray-50"),
                                "th": lambda c: rx.el.th(c, class_name="px-4 py-2.5 border border-gray-300 font-semibold text-gray-900"),
                                "td": lambda c: rx.el.td(c, class_name="px-4 py-2.5 border border-gray-300 text-gray-800"),
                                "code": lambda c: rx.el.code(c, class_name="bg-gray-100 text-red-600 px-1.5 py-0.5 rounded font-mono text-sm"),
                            }
                            # -----------------------------------------------------
                        ),
                        # ------------------------------------
                        class_name="text-sm text-gray-900 leading-relaxed overflow-x-auto",
                    )
                ),
                # ------------------------------------------
                
                # Tambahkan min-w-0 agar tabel dan blok kode tidak merusak layout
                class_name="flex flex-col min-w-0", 
            ),
            class_name=rx.cond(
                is_user,
                "max-w-3xl px-4 py-3 rounded-lg bg-gray-100 border border-gray-200",
                rx.cond(
                    msg["error"],
                    "max-w-3xl px-4 py-3 rounded-lg bg-red-50 border border-red-200",
                    # Tambahkan overflow-x-auto untuk jaga-jaga tabel yang sangat lebar
                    "max-w-3xl w-full px-4 py-3 rounded-lg bg-white border border-gray-200 overflow-x-auto",
                ),
            ),
        ),
        class_name=rx.cond(
            is_user,
            "flex justify-end px-6 py-2",
            "flex justify-start px-6 py-2",
        ),
    )


def example_prompt_card(item: dict[str, str]) -> rx.Component:
    return button(
        rx.el.div(
            rx.icon(item["icon"], class_name="text-gray-700 shrink-0 size-4"),
            rx.el.span(
                item["title"],
                class_name="text-sm font-medium text-gray-900",
            ),
            class_name="flex items-center gap-2 mb-1.5",
        ),
        rx.el.p(
            item["prompt"],
            class_name="text-xs text-gray-500 text-left line-clamp-2",
        ),
        on_click=lambda: ChatState.use_example_prompt(item["prompt"]),
        aria_label=f"Use example: {item['title']}",
        variant="outline",
        class_name="w-full p-3 block text-left transition-colors focus:ring-2 focus:ring-gray-900 focus:ring-offset-2",
    )


def empty_chat_state() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon(
                    "message-square",
                    class_name="text-gray-400 mb-3 size-7",
                ),
                rx.el.h2(
                    "How can I help?",
                    class_name="text-xl font-semibold text-gray-900 mb-1",
                ),
                rx.el.p(
                    "Configure a provider in Settings, pick a model, then send a message. Your API keys stay in your browser.",
                    class_name="text-sm text-gray-500 max-w-md",
                ),
                class_name="flex flex-col items-center text-center mb-6",
            ),
            rx.el.div(
                rx.foreach(EXAMPLE_PROMPTS, example_prompt_card),
                class_name="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-2xl",
            ),
            rx.el.div(
                rx.el.a(
                    button(
                        rx.icon("settings"),
                        rx.el.span("Open settings"),
                        variant="default",
                    ),
                    href="/settings",
                ),
                button(
                    rx.icon("plus"),
                    rx.el.span("New chat"),
                    on_click=ChatState.new_conversation,
                    variant="outline",
                    class_name="focus:ring-2 focus:ring-gray-900 focus:ring-offset-2",
                ),
                class_name="flex flex-wrap gap-3 mt-6 justify-center",
            ),
            class_name="flex flex-col items-center justify-center w-full",
        ),
        class_name="flex-1 flex items-center justify-center px-6 py-12 overflow-y-auto",
    )


def thinking_indicator() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    class_name="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce"
                ),
                rx.el.div(
                    class_name="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce",
                    style={"animation-delay": "0.15s"},
                ),
                rx.el.div(
                    class_name="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce",
                    style={"animation-delay": "0.3s"},
                ),
                class_name="flex items-center gap-1",
            ),
            class_name="max-w-3xl px-4 py-3 rounded-lg bg-white border border-gray-200",
        ),
        class_name="flex justify-start px-6 py-2",
    )


def chat_header() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            button(
                rx.icon("menu"),
                on_click=ChatState.toggle_sidebar,
                aria_label="Open conversations sidebar",
                variant="ghost",
                size="icon-sm",
                class_name="md:hidden -ml-2 text-gray-700 focus:ring-2 focus:ring-gray-900",
            ),
            rx.el.div(
                rx.el.h2(
                    rx.cond(
                        ChatState.has_active_conversation,
                        ChatState.active_conversation["title"],
                        "Omnichat",
                    ),
                    class_name="text-sm font-semibold text-gray-900 truncate",
                ),
                rx.cond(
                    ChatState.has_active_conversation,
                    rx.el.div(
                        rx.el.span(
                            ChatState.active_conversation["provider"],
                            class_name="text-xs text-gray-500 capitalize",
                        ),
                        rx.el.span("·", class_name="text-xs text-gray-400"),
                        rx.el.span(
                            ChatState.active_conversation["model"],
                            class_name="text-xs text-gray-500 font-mono truncate",
                        ),
                        class_name="flex items-center gap-1.5",
                    ),
                    rx.fragment(),
                ),
                class_name="flex flex-col min-w-0 flex-1",
            ),
            rx.el.a(
                button(
                    rx.icon("settings"),
                    variant="ghost",
                    size="icon-sm",
                    aria_label="Open settings",
                    class_name="text-gray-500 hover:text-gray-900 focus:ring-2 focus:ring-gray-900",
                ),
                href="/settings",
                class_name="shrink-0",
            ),
            class_name="flex items-center gap-3 w-full",
        ),
        class_name="border-b border-gray-200 px-4 md:px-6 py-3 bg-white",
    )


def composer() -> rx.Component:
    return rx.el.div(
        rx.cond(
            ChatState.last_error != "",
            rx.el.div(
                rx.icon(
                    "circle-alert",
                    class_name="text-red-600 shrink-0 mt-0.5 size-4",
                ),
                rx.el.p(
                    ChatState.last_error, class_name="text-xs text-red-700"
                ),
                class_name="flex items-start gap-2 mb-2 px-3 py-2 bg-red-50 border border-red-200 rounded-md",
            ),
            rx.fragment(),
        ),
        rx.el.form(
            rx.el.div(
                rx.el.textarea(
                    placeholder="Send a message...",
                    default_value=ChatState.composer_input,
                    on_change=ChatState.set_composer_input.debounce(150),
                    rows=2,
                    class_name="w-full px-3 py-2.5 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900 resize-none",
                ),
                rx.el.div(
                    rx.el.div(
                        rx.icon("info", class_name="size-3"),
                        rx.el.span("Configure provider and model in Settings"),
                        class_name="flex items-center gap-1 text-xs text-gray-500",
                    ),
                    button(
                        rx.el.span(rx.cond(ChatState.is_sending, "Sending", "Send")),
                        type="submit",
                        variant="default",
                        loading=ChatState.is_sending,
                    ),
                    class_name="flex items-center justify-between mt-2",
                ),
                class_name="flex flex-col",
            ),
            on_submit=ChatState.send_message.prevent_default,
            reset_on_submit=False,
        ),
        class_name="border-t border-gray-200 bg-white px-6 py-4",
    )


def chat_main() -> rx.Component:
    return rx.el.div(
        chat_header(),
        rx.cond(
            ChatState.has_active_conversation
            & (ChatState.active_messages.length() > 0),
            rx.el.div(
                rx.foreach(ChatState.active_messages, message_bubble),
                rx.cond(
                    ChatState.is_sending, thinking_indicator(), rx.fragment()
                ),
                class_name="flex-1 overflow-y-auto py-4",
            ),
            empty_chat_state(),
        ),
        composer(),
        class_name="flex-1 flex flex-col h-screen bg-gray-50 min-w-0",
    )


def chat_page() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            mobile_overlay(),
            chat_sidebar(),
            chat_main(),
            class_name="flex h-screen w-full",
        ),
        class_name="font-['Inter'] bg-gray-50 text-gray-900",
    )