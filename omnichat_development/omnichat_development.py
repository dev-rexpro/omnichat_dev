import reflex as rx
from omnichat_development.components.settings_page import settings_page
from omnichat_development.components.chat_page import chat_page


def index() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            rx.el.div(
                rx.icon("zap", size=20, class_name="text-gray-900"),
                rx.el.span(
                    "Omnichat",
                    class_name="text-base font-semibold text-gray-900",
                ),
                class_name="flex items-center gap-2 mb-8",
            ),
            rx.el.h1(
                "Bring your own keys.",
                class_name="text-4xl font-semibold text-gray-900 tracking-tight mb-3",
            ),
            rx.el.p(
                "Connect Hugging Face, OpenRouter, Gemini, Groq, or any OpenAI-compatible endpoint. Configure providers, fetch models, and chat — all from one neutral interface.",
                class_name="text-gray-600 mb-8 max-w-xl",
            ),
            rx.el.div(
                rx.el.a(
                    rx.el.button(
                        "Open chat",
                        rx.icon("arrow-right", size=16),
                        class_name="bg-gray-900 text-white px-5 py-2.5 rounded-md hover:bg-gray-800 transition-colors flex items-center gap-2 font-medium text-sm",
                    ),
                    href="/chat",
                ),
                rx.el.a(
                    rx.el.button(
                        "Configure providers",
                        class_name="bg-white text-gray-900 border border-gray-300 px-5 py-2.5 rounded-md hover:bg-gray-50 transition-colors flex items-center gap-2 font-medium text-sm",
                    ),
                    href="/settings",
                ),
                class_name="flex gap-3",
            ),
            class_name="flex flex-col items-start justify-center min-h-screen max-w-2xl mx-auto px-8",
        ),
        class_name="font-['Inter'] bg-gray-50 min-h-screen",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    # --- TAMBAHKAN STYLESHEETS KATEX DI SINI ---
    stylesheets=[
        "https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css",
    ],
    # -------------------------------------------
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(
            rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""
        ),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index, route="/")
app.add_page(settings_page, route="/settings")
app.add_page(chat_page, route="/chat")