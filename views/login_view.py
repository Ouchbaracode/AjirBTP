import flet as ft

def LoginView(page: ft.Page):
    email = ft.TextField(label="Email", width=300)
    password = ft.TextField(label="Password", password=True, can_reveal_password=True, width=300)
    
    def login_click(e):
        if not email.value:
            email.error_text = "Please enter your email"
            page.update()
        elif not password.value:
            password.error_text = "Please enter your password"
            page.update()
        else:
            # Add logic here for authentication
            print(f"Login attempt with: {email.value}")
            page.snack_bar = ft.SnackBar(ft.Text("Login successful!"))
            page.snack_bar.open = True
            page.update()

    return ft.View(
        route="/login",
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Welcome Back", size=30, weight=ft.FontWeight.BOLD),
                        ft.Text("Sign in to continue", size=16),
                        ft.Divider(height=20, color="transparent"),
                        email,
                        password,
                        ft.Container(
                            content=ft.Row(
                                [
                                    ft.TextButton("Forgot Password?", on_click=lambda _: print("Forgot Password Clicked")),
                                ],
                                alignment=ft.MainAxisAlignment.END,
                            ),
                            width=300,
                        ),
                        ft.ElevatedButton("Login", on_click=login_click, width=300),
                        ft.Divider(height=20, color="transparent"),
                        ft.Row(
                            [
                                ft.Text("Don't have an account?"),
                                ft.TextButton("Register", on_click=lambda _: page.go("/register")),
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
