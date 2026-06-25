import reflex as rx
from omnichat_development.states.settings_state import SettingsState
from omnichat_development.components.providers_section import providers_section
from omnichat_development.components.settings_sections import (
    general_section,
    ui_section,
    voice_section,
    conversations_section,
    data_section,
    advanced_section,
    experimental_section,
)

# Icon "layout" sudah diganti menjadi "layout-dashboard" di bawah ini
SECTIONS: list[tuple[str, str, str]] = [
    ("general", "General", "settings"),
    ("providers", "Providers", "plug"),
    ("ui", "Interface", "layout-dashboard"), 
    ("voice", "Voice", "mic"),
    ("conversations", "Conversations", "messages-square"),
    ("data", "Data", "database"),
    ("advanced", "Advanced", "sliders-horizontal"),
    ("experimental", "Experimental", "flask-conical"),
]


def nav_item(item_id: str, name: str, icon: str) -> rx.Component:
    is_active = SettingsState.active_section == item_id
    return rx.el.button(
        rx.icon(icon, size=16),
        rx.el.span(name),
        on_click=lambda: SettingsState.set_active_section(item_id),
        class_name=rx.cond(
            is_active,
            "w-full flex items-center gap-3 px-3 py-2 text-sm font-medium text-gray-900 bg-gray-100 rounded-md",
            "w-full flex items-center gap-3 px-3 py-2 text-sm font-medium text-gray-600 hover:text-gray-900 hover:bg-gray-50 rounded-md",
        ),
    )


def settings_sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.a(
                rx.icon("zap", size=16, class_name="text-gray-900"),
                rx.el.span(
                    "Omnichat", class_name="text-sm font-semibold text-gray-900"
                ),
                href="/",
                class_name="flex items-center gap-2 px-3 py-2 mb-2",
            ),
            rx.el.p(
                "Settings",
                class_name="text-xs font-semibold text-gray-500 uppercase tracking-wide px-3 mb-2 mt-4",
            ),
            rx.el.nav(
                *[nav_item(sid, name, icon) for sid, name, icon in SECTIONS],
                class_name="flex flex-col gap-0.5",
            ),
            class_name="p-3",
        ),
        class_name="w-64 shrink-0 border-r border-gray-200 bg-white min-h-screen",
    )


def settings_content() -> rx.Component:
    return rx.el.div(
        rx.match(
            SettingsState.active_section,
            ("general", general_section()),
            ("providers", providers_section()),
            ("ui", ui_section()),
            ("voice", voice_section()),
            ("conversations", conversations_section()),
            ("data", data_section()),
            ("advanced", advanced_section()),
            ("experimental", experimental_section()),
            general_section(),
        ),
        class_name="flex-1 max-w-3xl mx-auto p-8 w-full",
    )


def settings_page() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            settings_sidebar(),
            settings_content(),
            class_name="flex min-h-screen w-full",
        ),
        class_name="font-['Inter'] bg-gray-50 min-h-screen text-gray-900",
    )