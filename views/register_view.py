import flet as ft
from db import AuthService
from session import SessionManager
from views.components import snack_bar

def RegisterView(page: ft.Page):
    # Full Name input field
    full_name = ft.TextField(
        label="Full Name",
        hint_text="John Doe",
        prefix_icon=ft.Icons.PERSON_OUTLINED,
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
    
    # Business Name input field
    business_name = ft.TextField(
        label="Business Name",
        hint_text="Doe Construction Ltd.",
        prefix_icon=ft.Icons.BUSINESS_OUTLINED,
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
    
    # Email input field
    email = ft.TextField(
        label="Email Address",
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
    
    # Password strength indicator
    password_strength_bar = ft.Container(
        width=0,
        height=4,
        bgcolor="#FF5252",
        border_radius=2,
    )
    
    password_strength_text = ft.Text(
        "Weak",
        size=13,
        color="#FF5252",
        weight=ft.FontWeight.W_500,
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
        )
    )
    
    # Terms and conditions checkbox
    terms_checkbox = ft.Checkbox(
        value=False,
        fill_color=ft.Colors.with_opacity(0.1, "#F5A623"),
        check_color="#F5A623",
    )
    
    def back_click(e):
        page.go("/login")

    def create_account_click(e):
        # Validation — show snackbar for each missing field
        if not full_name.value.strip():
            snack_bar(page, "Please enter your full name")
            return
        if not business_name.value.strip():
            snack_bar(page, "Please enter your business name")
            return
        if not email.value.strip():
            snack_bar(page, "Please enter your email address")
            return
        if not password.value:
            snack_bar(page, "Please enter a password")
            return
        if len(password.value) < 8:
            snack_bar(page, "Password must be at least 8 characters")
            return
        if not terms_checkbox.value:
            snack_bar(page, "Please agree to the Terms of Service and Privacy Policy")
            return

        # Attempt registration
        print(f"Creating account for: {email.value}")
        try:
            user = AuthService.register_user(
                email=email.value.strip(),
                password=password.value,
                full_name=full_name.value.strip(),
                business_name=business_name.value.strip()
            )
        except Exception as ex:
            print(f"Registration error: {ex}")
            snack_bar(page, f"Registration failed: {ex}")
            return

        if user:
            SessionManager.login(user)
            snack_bar(page, "Account created successfully!", kind="success")
            page.go("/dashboard")
        else:
            snack_bar(page, "This email is already registered. Please log in.")

    def login_click(e):
        page.go("/login")


    return ft.View(
        route="/register",
        scroll=ft.ScrollMode.HIDDEN,
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        # Back button
                        ft.Container(
                            content=ft.IconButton(
                                icon=ft.Icons.ARROW_BACK,
                                icon_size=28,
                                icon_color="#2C3E50",
                                on_click=back_click,
                            ),
                            alignment=ft.Alignment.TOP_LEFT,
                            width=580,
                            margin=ft.Margin.only(bottom=20),
                        ),

                        # Title section
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Create Business Accoun",
                                        size=34,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Container(height=5),
                                    ft.Text(
                                        "Manage your equipment rentals efficiently.",
                                        size=15,
                                        color="#7F8C8D",
                                    ),
                                ],
                                spacing=0,
                                horizontal_alignment=ft.CrossAxisAlignment.START,
                            ),
                            width=580,
                            margin=ft.Margin.only(bottom=30),
                        ),

                        # Full Name field
                        full_name,

                        ft.Container(height=20),

                        # Business Name field
                        business_name,

                        ft.Container(height=20),

                        # Email field
                        email,

                        ft.Container(height=20),

                        # Password field
                        password,
                        ft.Container(height=16),

                        # Terms and conditions checkbox
                        ft.Container(
                            content=ft.Row(
                                [
                                    terms_checkbox,
                                    ft.Text(
                                        "I agree to the Terms of Service and Privacy Policy",
                                        size=13,
                                        color="#4A4A4A",
                                        expand=True,
                                    ),
                                ],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=4,
                            ),
                            width=580,
                        ),
                        ft.Container(height=16),

                        # Create Account button
                        ft.Container(
                            content=ft.FilledButton(
                                "Create Account",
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
                                on_click=create_account_click,
                            ),
                            margin=ft.Margin.only(bottom=30),
                        ),
                        
                        # Already have an account section
                        ft.Container(
                            content=ft.Row(
                                [
                                    ft.Text(
                                        "Already have an account? ",
                                        size=15,
                                        color="#7F8C8D",
                                    ),
                                    ft.TextButton(
                                        "Log In",
                                        style=ft.ButtonStyle(
                                            color="#F5A623",
                                            padding=0,
                                        ),
                                        on_click=login_click,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=0,
                            ),
                            margin=ft.Margin.only(bottom=20),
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
