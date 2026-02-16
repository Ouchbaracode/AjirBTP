import flet as ft
from views.login_view import LoginView
from views.register_view import RegisterView

def main(page: ft.Page):
    page.title = "AjirBTP"
    page.theme_mode = ft.ThemeMode.LIGHT
    
    def route_change(route):
        page.views.clear()
        if page.route == "/login":
            page.views.append(LoginView(page))
        elif page.route == "/register":
            page.views.append(RegisterView(page))
        else:
            # Default route
            page.views.append(LoginView(page))
        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # Start at login
    page.go("/login")

if __name__ == "__main__":
    ft.app(target=main)
