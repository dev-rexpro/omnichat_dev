import reflex as rx
from typing import Literal
from reflex.components.core.cond import cond
from reflex.components.el import Button as BaseButton
from reflex.vars.base import Var
from omnichat_development.states.settings_state import SettingsState, ModelInfo

# ==========================================
# BURIDAN BUTTON COMPONENT IMPLEMENTATION
# ==========================================

LiteralButtonVariant = Literal[
    "primary", "destructive", "outline", "secondary", "ghost", "link", "dark"
]
LiteralButtonSize = Literal[
    "xs", "sm", "md", "lg", "xl", "icon-xs", "icon-sm", "icon-md", "icon-lg", "icon-xl"
]

DEFAULT_CLASS_NAME = (
    "inline-flex items-center justify-center gap-2 whitespace-nowrap "
    "rounded-md text-sm font-medium transition-all "
    "disabled:pointer-events-none disabled:opacity-50 outline-none "
    "[&_svg]:pointer-events-none [&_svg:not([class*='size-'])]:size-4 "
    "[&_svg]:shrink-0 shrink-0"
)

BUTTON_VARIANTS = {
    "variant": {
        "default": "bg-gray-900 text-white hover:bg-gray-800",
        "destructive": "bg-red-600 text-white hover:bg-red-700",
        "outline": "border border-gray-300 bg-white shadow-xs hover:bg-gray-50 hover:text-gray-900",
        "secondary": "bg-gray-100 text-gray-900 hover:bg-gray-200",
        "ghost": "hover:bg-gray-100 hover:text-gray-900",
        "link": "text-gray-900 underline-offset-4 hover:underline",
    },
    "size": {
        "default": "h-9 px-4 py-2",
        "sm": "h-8 rounded-md gap-1.5 px-3",
        "lg": "h-10 rounded-md px-6",
        "icon": "size-9 p-2",
        "icon-sm": "size-8 p-1.5",
        "icon-lg": "size-10 p-2.5",
    },
}

class Button(BaseButton):
    """A custom button component from Buridan."""
    variant: Var[LiteralButtonVariant]
    size: Var[LiteralButtonSize]
    loading: Var[bool]

    @classmethod
    def create(cls, *children, **props) -> BaseButton:
        variant = props.pop("variant", "default")
        size = props.pop("size", "default")
        loading = props.pop("loading", False)
        disabled = props.pop("disabled", False)

        v_class = BUTTON_VARIANTS["variant"].get(variant, BUTTON_VARIANTS["variant"]["default"])
        s_class = BUTTON_VARIANTS["size"].get(size, BUTTON_VARIANTS["size"]["default"])
        
        custom_class = props.pop("class_name", "")
        button_classes = f"{DEFAULT_CLASS_NAME} {v_class} {s_class} {custom_class}".strip()

        props["class_name"] = button_classes
        children_list = list(children)

        spinner_icon = rx.icon("loader-circle", class_name="animate-spin size-4")

        if isinstance(loading, Var):
            props["disabled"] = cond(loading, True, disabled)
            children_list.insert(0, cond(loading, spinner_icon))
        else:
            props["disabled"] = True if loading else disabled
            if loading:
                children_list.insert(0, spinner_icon)

        return super().create(*children_list, **props)

button = Button.create

# ==========================================
# OMNICHAT ORIGINAL UI COMPONENTS
# ==========================================

def panel(*children, **props) -> rx.Component:
    cls = "bg-white border border-gray-200 rounded-lg p-6 " + props.pop("class_name", "")
    return rx.el.div(*children, class_name=cls, **props)

def label(text: str, hint: str = "") -> rx.Component:
    return rx.el.div(
        rx.el.label(text, class_name="text-sm font-medium text-gray-900"),
        rx.cond(hint != "", rx.el.p(hint, class_name="text-xs text-gray-500 mt-0.5"), rx.fragment()),
        class_name="mb-2",
    )

def text_input(value, on_change, placeholder: str = "", input_type: str = "text", **kwargs) -> rx.Component:
    return rx.el.input(
        default_value=value,
        on_change=on_change.debounce(400),
        placeholder=placeholder,
        type=input_type,
        class_name="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-900 focus:border-gray-900",
        **kwargs,
    )

def primary_btn(text: str | rx.Component, on_click=None, **kwargs) -> rx.Component:
    return rx.el.button(text, on_click=on_click, class_name="px-4 py-2 text-sm font-medium bg-gray-900 text-white rounded-md hover:bg-gray-800 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2", **kwargs)

def secondary_btn(text: str | rx.Component, on_click=None, **kwargs) -> rx.Component:
    return rx.el.button(text, on_click=on_click, class_name="px-4 py-2 text-sm font-medium bg-white text-gray-900 border border-gray-300 rounded-md hover:bg-gray-50 transition-colors flex items-center gap-2", **kwargs)

def danger_btn(text: str | rx.Component, on_click=None, **kwargs) -> rx.Component:
    return rx.el.button(text, on_click=on_click, class_name="px-4 py-2 text-sm font-medium bg-white text-red-600 border border-red-200 rounded-md hover:bg-red-50 transition-colors flex items-center gap-2", **kwargs)

def toggle_row(title: str, description: str, checked, on_click) -> rx.Component:
    return rx.el.div(
        rx.el.div(rx.el.p(title, class_name="text-sm font-medium text-gray-900"), rx.el.p(description, class_name="text-xs text-gray-500 mt-0.5")),
        rx.el.button(
            rx.el.span(class_name=rx.cond(checked, "inline-block w-4 h-4 bg-white rounded-full transform translate-x-5 transition-transform", "inline-block w-4 h-4 bg-white rounded-full transform translate-x-1 transition-transform")),
            on_click=on_click, type="button", class_name=rx.cond(checked, "w-10 h-6 rounded-full flex items-center bg-gray-900 transition-colors", "w-10 h-6 rounded-full flex items-center bg-gray-300 transition-colors")
        ),
        class_name="flex items-center justify-between py-3 border-b border-gray-100 last:border-0",
    )

def select_field(value, on_change, options: list[tuple[str, str]]) -> rx.Component:
    return rx.el.div(
        rx.el.select(*[rx.el.option(name, value=val) for val, name in options], value=value, on_change=on_change, class_name="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-gray-900 appearance-none cursor-pointer focus:outline-none focus:ring-2 focus:ring-gray-900 pr-9"),
        rx.icon("chevron-down", size=16, class_name="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none"),
        class_name="relative",
    )