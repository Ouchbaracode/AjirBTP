import flet as ft

from views.dashboard_view import DashboardView 
from views.equipement_view import EquipmentView
from views.custumer_view import CustomerView
from views.add_equipement import AddEquipmentView
from views.add_customer import AddCustomerView
from views.add_rental import AddRentalView 
from views.rentals_view import ActiveRentalsView
from views.profile_view import ProfileView
from views.login_view import LoginView
from views.register_view import RegisterView
from session import SessionManager

navigation_history = [] 

        
def main(page: ft.Page):
    page.title = "AjirBTP"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 400   
    page.window.height = 780 
    page.padding = 1 
    page.bgcolor = "#f5f5f5"
    page.scroll = ft.ScrollMode.HIDDEN
    

    def go_to(route):
        """Navigate to a route"""
        page.go(route)

    def show_exit_dialog():
        """Show exit confirmation dialog"""
        def close_dialog(e):
            dialog.open = False
            page.update()

        def exit_app(e):
            page.close()

        dialog = ft.AlertDialog(
            title=ft.Text("Exit App"),
            content=ft.Text("Do you want to exit the application?"),
            actions=[
                ft.TextButton("Cancel", on_click=close_dialog),
                ft.TextButton("Exit", on_click=exit_app),
            ],
        )

        page.open(dialog)
        dialog.open = True
        page.update()

    
    def not_found_view():
        """404 view"""
        content = ft.Column([
            ft.Icon(ft.Icons.ERROR, size=100, color=ft.Colors.RED),
            ft.Text("404 - Page Not Found", size=24, weight=ft.FontWeight.BOLD),
            ft.Text("The page you're looking for doesn't exist."),
            ft.Container(height=20),
            ft.FilledButton(
                "Go to Dashboard",
                on_click=lambda _: go_to("/dashboard")
            )
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        
        return ft.View(
            route="/404",
            controls=[
                ft.Container(
                    content=content,
                    expand=True,
                    alignment=ft.alignment.center
                )
            ]
        )
    
    def route_change(route):
        page.views.clear()
        
        # Auth Check
        current_route = page.route
        public_routes = ["/login", "/register"]
        
        if current_route not in public_routes and not SessionManager.is_authenticated():
            print(f"Unauthorized access to {current_route}, diverting to login")
            page.go("/login")
            return

        if page.route == "/dashboard":
            page.views.append(DashboardView(page))
        elif page.route == "/inventory":
            page.views.append(EquipmentView(page))
        elif page.route == "/customers":
            page.views.append(CustomerView(page))
        elif page.route == "/add-equipment": 
            page.views.append(AddEquipmentView(page))
        elif page.route == "/add-customer": 
            page.views.append(AddCustomerView(page))
        elif page.route == "/add-rental": 
            page.views.append(AddRentalView(page))
        elif page.route == "/rentals": 
            page.views.append(ActiveRentalsView(page))
        elif page.route == "/profile":
            page.views.append(ProfileView(page))
        elif page.route == "/login":
            page.views.append(LoginView(page))
        elif page.route == "/register":
            page.views.append(RegisterView(page))
        
        else:
            page.views.append(LoginView(page))
        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # Start app
    page.go("/login")

if __name__ == "__main__":
    ft.run(main)

