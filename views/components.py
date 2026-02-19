import flet as ft

def create_app_bar(title, show_nav=True, actions=None, on_back=None):
    """Create app bar with consistent styling"""
    leading = None
    if not show_nav:
        leading = ft.IconButton(
            ft.Icons.ARROW_BACK,
            on_click=on_back
        )
    
    return ft.AppBar(
        leading=leading,
        leading_width=40,
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        center_title=True,
        bgcolor="#FFFFFF",
        actions=actions or []
    )


def snack_bar(page: ft.Page, message: str, kind: str = "error"):
    """
    Show a snackbar message.

    Args:
        page:    The current Flet page.
        message: Text to display.
        kind:    'error'   → red   (#FF5252)
                 'success' → green (#4CAF50)
                 'info'    → blue  (#2196F3)
    """
    colors = {
        "error":   "#FF5252",
        "success": "#4CAF50",
        "info":    "#2196F3",
    }
    bgcolor = colors.get(kind, "#FF5252")
    page.show_dialog(
        ft.SnackBar(
            ft.Text(message, color="#FFFFFF"),
            bgcolor=bgcolor,
        )
    )
    page.update()
