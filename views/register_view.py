import flet as ft

def RegisterView(page: ft.Page):
    full_name = ft.TextField(label="Full Name", width=300)
    email = ft.TextField(label="Email", width=300)
    password = ft.TextField(label="Password", password=True, can_reveal_password=True, width=300)
    confirm_password = ft.TextField(label="Confirm Password", password=True, can_reveal_password=True, width=300)

    def register_click(e):
        if not full_name.value:
            full_name.error_text = "Please enter your full name"
            page.update()
        elif not email.value:
            email.error_text = "Please enter your email"
            page.update()
        elif not password.value:
            password.error_text = "Please enter your password"
            page.update()
        elif not confirm_password.value:
            confirm_password.error_text = "Please confirm your password"
            page.update()
        elif password.value != confirm_password.value:
            confirm_password.error_text = "Passwords do not match"
            page.update()
        else:
            # Add logic here for registration
            print(f"Register attempt with: {email.value}")
            page.snack_bar = ft.SnackBar(ft.Text("Registration successful!"))
            page.snack_bar.open = True
            page.update()

    return ft.View(
        route="/register",
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Create Account", size=30, weight=ft.FontWeight.BOLD),
                        ft.Text("Sign up to get started", size=16),
                        ft.Divider(height=20, color="transparent"),
                        full_name,
                        email,
                        password,
                        confirm_password,
                        ft.Divider(height=20, color="transparent"),
                        ft.ElevatedButton("Register", on_click=register_click, width=300),
                        ft.Divider(height=20, color="transparent"),
                        ft.Row(
                            [
                                ft.Text("Already have an account?"),
                                ft.TextButton("Login", on_click=lambda _: page.go("/login")),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                alignment=ft.Alignment(0, 0),
                expand=True,
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
