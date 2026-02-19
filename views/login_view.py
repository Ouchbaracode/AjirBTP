import flet as ft
from db import AuthService
from session import SessionManager
from views.components import snack_bar

def LoginView(page: ft.Page):
    # Email input field
    email = ft.TextField(
        label="Work Email",
        hint_text="name@company.com",
        prefix_icon=ft.Icons.EMAIL_OUTLINED,
        width=580,
        height=60,
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E5E5E5",
        focused_border_color="#F5A623",
        focused_bgcolor="#FFFFFF",
        text_size=16,
        label_style=ft.TextStyle(
            size=14,
            weight=ft.FontWeight.W_500,
            color="#4A4A4A"
        ),
    )
    
    # Password input field
    password = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.Icons.LOCK_OUTLINED,
        width=580,
        height=60,
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E5E5E5",
        focused_border_color="#F5A623",
        focused_bgcolor="#FFFFFF",
        text_size=16,
        label_style=ft.TextStyle(
            size=14,
            weight=ft.FontWeight.W_500,
            color="#4A4A4A"
        ),
    )
    
    # Remember me checkbox
    remember_checkbox = ft.Checkbox(
        label="Remember me",
        value=False,
        fill_color=ft.Colors.with_opacity(0.1, "#F5A623"),
        check_color="#F5A623",
    )
    
    def login_click(e):
        if not email.value.strip():
            snack_bar(page, "Please enter your email")
            return
        if not password.value:
            snack_bar(page, "Please enter your password")
            return

        print(f"Login attempt with: {email.value}")
        try:
            user = AuthService.login_user(email.value.strip(), password.value)
        except Exception as ex:
            print(f"Login error: {ex}")
            snack_bar(page, f"Login failed: {ex}")
            return

        if user:
            SessionManager.login(user)
            page.go("/dashboard")
        else:
            snack_bar(page, "Invalid email or password")

    def forgot_password_click(e):
        print("Forgot Password Clicked")
        snack_bar(page, "Password reset link will be sent to your email.", kind="info")

    def google_signin_click(e):
        print("Google Sign-In Clicked")
        snack_bar(page, "Google Sign-In is not available yet.", kind="info")

    return ft.View(
        route="/login",
        scroll=ft.ScrollMode.HIDDEN, 
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        # Logo and branding
                        ft.Container(
                            content=ft.Column(
                                [
                                    # Logo icon
                                    ft.Container(
                                        content=ft.Icon(
                                            ft.Icons.CONSTRUCTION,
                                            size=30,
                                            color="#F5A623",
                                        ),
                                        width=80,
                                        height=80,
                                        bgcolor="#FFF9E6",
                                        border_radius=20,
                                        alignment=ft.Alignment.CENTER,
                                    ),
                                    ft.Container(height=10),
                                    # App name
                                    ft.Text(
                                        "AjirBTP",
                                        size=30,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    # Tagline
                                    ft.Text(
                                        "Efficient fleet management for pros.",
                                        size=16, 
                                        color="#7F8C8D",
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            margin=ft.Margin.only(bottom=40),
                        ),
                        
                        # Welcome back section
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Welcome Back",
                                        size=25,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Text(
                                        "Please enter your details to sign in.",
                                        size=15,
                                        color="#7F8C8D",
                                    ),
                                ],
                                spacing=5,
                                horizontal_alignment=ft.CrossAxisAlignment.START,
                            ),
                            width=580,
                            margin=ft.Margin.only(bottom=30),
                        ),
                        
                        # Email field
                        email,
                        
                        ft.Container(height=20),
                        
                        # Password field
                        password,
                        
                        # Remember me and Forgot password row
                        ft.Container(
                            content=ft.Row(
                                [
                                    remember_checkbox,
                                    ft.TextButton(
                                        "Forgot password?",
                                        style=ft.ButtonStyle(
                                            color="#F5A623",
                                        ),
                                        on_click=forgot_password_click,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            width=580,
                            margin=ft.Margin.only(top=10, bottom=20),
                        ),
                        
                        # Login button
                        ft.Container(
                            content=ft.FilledButton(
                                "Log In",
                                width=580,
                                height=56,
                                style=ft.ButtonStyle(
                                    bgcolor="#F5A623",
                                    color="#FFFFFF",
                                    text_style=ft.TextStyle(
                                        size=16,
                                        weight=ft.FontWeight.W_600,
                                    ),
                                    shape=ft.RoundedRectangleBorder(radius=12),
                                ),
                                on_click=login_click,
                            ),
                            margin=ft.Margin.only(bottom=20),
                        ),
        
                        
                        # Don't have an account section
                        ft.Container(
                            content=ft.Row(
                                [
                                    ft.Text(
                                        "Don't have an account? ",
                                        size=15,
                                        color="#7F8C8D",
                                    ),
                                    ft.TextButton(
                                        "Create Account",
                                        style=ft.ButtonStyle(
                                            color="#F5A623",
                                            padding=0,
                                        ),
                                        on_click=lambda _: page.go("/register"),
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=0,
                            ),
                            margin=ft.Margin.only(bottom=40),
                        ),
                        
                        # Footer
                        ft.Container(
                            content=ft.Text(
                                "© 2023 AjirBTP Inc. v2.4.0",
                                size=12,
                                color="#B0B0B0",
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                ),
                alignment=ft.Alignment.CENTER,
                expand=True,
                bgcolor="#F5F5F5",
                padding=40,
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        bgcolor="#F5F5F5",
    )
