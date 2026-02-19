import flet as ft
from views.components import create_app_bar
from db import CustomerService, ActivityService
from session import SessionManager


def AddCustomerView(page: ft.Page):

    # ─────────────────────────────────────────
    #  Field factory helpers
    # ─────────────────────────────────────────
    def make_field(hint: str, icon, keyboard_type=ft.KeyboardType.TEXT):
        return ft.TextField(
            hint_text=hint,
            hint_style=ft.TextStyle(color="#BDBDBD"),
            prefix_icon=icon,
            border_radius=12,
            bgcolor="#FFFFFF",
            border_color="#E8E8E8",
            focused_border_color="#F5A623",
            focused_bgcolor="#FFFFFF",
            text_size=15,
            height=54,
            color="#2C3E50",
            keyboard_type=keyboard_type,
            content_padding=ft.Padding.symmetric(horizontal=4, vertical=0),
            cursor_color="#F5A623",
        )

    def make_plain_field(hint: str, keyboard_type=ft.KeyboardType.TEXT):
        return ft.TextField(
            hint_text=hint,
            hint_style=ft.TextStyle(color="#BDBDBD"),
            border_radius=12,
            bgcolor="#FFFFFF",
            border_color="#E8E8E8",
            focused_border_color="#F5A623",
            focused_bgcolor="#FFFFFF",
            text_size=15,
            height=54,
            color="#2C3E50",
            keyboard_type=keyboard_type,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
            cursor_color="#F5A623",
        )

    # ─────────────────────────────────────────
    #  Contact fields
    # ─────────────────────────────────────────
    full_name    = make_field("Rachid Karim",               ft.Icons.BADGE_OUTLINED)
    company_name = make_field("Acme Construction Inc.", ft.Icons.BUSINESS_OUTLINED)
    phone_number = make_field("+212 666666666",         ft.Icons.PHONE_OUTLINED,
                              keyboard_type=ft.KeyboardType.PHONE)
    email        = make_field("karim@ajirBTP.com",          ft.Icons.EMAIL_OUTLINED,
                              keyboard_type=ft.KeyboardType.EMAIL)

    # ─────────────────────────────────────────
    #  Billing fields
    # ─────────────────────────────────────────
    street  = make_field("123 Builder Lane", ft.Icons.LOCATION_ON_OUTLINED)
    city    = make_plain_field("Metropolis")
    state   = make_plain_field("CA")
    zipcode = make_plain_field("90210", keyboard_type=ft.KeyboardType.NUMBER)

    # ─────────────────────────────────────────
    #  Section header
    # ─────────────────────────────────────────
    def section_header(icon, title: str):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(icon, size=22, color="#F5A623"),
                    ft.Text(
                        title,
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color="#2C3E50",
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            margin=ft.Margin.only(bottom=18),
        )

    # ─────────────────────────────────────────
    #  Field label
    # ─────────────────────────────────────────
    def field_label(text: str):
        return ft.Container(
            content=ft.Text(
                text,
                size=13,
                weight=ft.FontWeight.W_500,
                color="#7F8C8D",
            ),
            margin=ft.Margin.only(bottom=6),
        )

    # ─────────────────────────────────────────
    #  Validation & save
    # ─────────────────────────────────────────
    def on_save(e):
        errors = False

        if not full_name.value:
            full_name.error_text = "Required"
            errors = True
        else:
            full_name.error_text = ""

        if not phone_number.value and not email.value:
            phone_number.error_text = "Phone or email required"
            email.error_text = "Phone or email required"
            errors = True
        else:
            phone_number.error_text = ""
            email.error_text = ""

        if errors:
            page.update()
            return
            
        try:
            CustomerService.create_customer(
                owner_uid=SessionManager.get_user_id(),
                full_name=full_name.value,
                company_name=company_name.value or "",
                phone=phone_number.value or "",
                email=email.value or "",
                address={
                    "street": street.value or "",
                    "city": city.value or "",
                    "state": state.value or "",
                    "zip": zipcode.value or "",
                },
            )
            ActivityService.create_activity(
                activity_type="customer",
                title="New Customer",
                subtitle=f"{full_name.value} • {company_name.value or 'No Company'}",
                owner_uid=SessionManager.get_user_id(),
                status="Good",
            )
            snack_bar = ft.SnackBar(
                ft.Text("Customer saved successfully!", color="#FFFFFF"),
                bgcolor="#4CAF50",
            )
            page.show_dialog(snack_bar)
            page.update()
            page.go("/customers")
        except Exception as ex:
            snack_bar = ft.SnackBar(
                ft.Text(f"Error: {ex}", color="#FFFFFF"),
                bgcolor="#E53935",
            )
            page.show_dialog(snack_bar)
            page.update()

    def on_cancel(e):
        page.go("/customers")

    # ─────────────────────────────────────────
    #  App bar  ← back arrow + Cancel text
    # ─────────────────────────────────────────
    app_bar = create_app_bar(
        title="New Customer",
        show_nav=False,
        actions=[
            ft.TextButton(
                "Cancel",
                style=ft.ButtonStyle(color="#F5A623"),
                on_click=on_cancel,
            )
        ],
    )
    app_bar.leading = ft.IconButton(
        icon=ft.Icons.ARROW_BACK,
        icon_color="#2C3E50",
        icon_size=22,
        on_click=on_cancel,
    )
    app_bar.leading_width = 48

    # ─────────────────────────────────────────
    #  View
    # ─────────────────────────────────────────
    return ft.View(
        route="/add-customer",
        scroll=ft.ScrollMode.HIDDEN,
        bgcolor="#F2F2F0",
        appbar=app_bar,
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Container(height=10),

                        # ══ CONTACT INFORMATION ══════════════
                        section_header(ft.Icons.PERSON_ADD_OUTLINED, "Contact Information"),

                        field_label("Full Name"),
                        full_name,
                        ft.Container(height=12),

                        field_label("Company Name"),
                        company_name,
                        ft.Container(height=12),

                        field_label("Phone Number"),
                        phone_number,
                        ft.Container(height=12),

                        field_label("Email Address"),
                        email,

                        # divider between sections
                        ft.Container(height=30),
                        ft.Divider(height=1, color="#E0E0E0"),
                        ft.Container(height=24),

                        # ══ BILLING ADDRESS ══════════════════
                        section_header(ft.Icons.RECEIPT_LONG_OUTLINED, "Billing Address"),

                        field_label("Street Address"),
                        street,
                        ft.Container(height=12),

                        field_label("City"),
                        city,
                        ft.Container(height=12),

                        # State + ZIP side by side
                        ft.Row(
                            [
                                ft.Column(
                                    [
                                        field_label("State"),
                                        ft.Container(
                                            content=state,
                                            expand=True,
                                        ),
                                    ],
                                    spacing=0,
                                    expand=2,
                                ),
                                ft.Container(width=12),
                                ft.Column(
                                    [
                                        field_label("ZIP Code"),
                                        ft.Container(
                                            content=zipcode,
                                            expand=True,
                                        ),
                                    ],
                                    spacing=0,
                                    expand=3,
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        ),

                        # ── Save button ──────────────────────
                        ft.Container(height=36),
                        ft.ElevatedButton(
                            content=ft.Text(
                                "SAVE CUSTOMER",
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color="#2C3E50",
                            ),
                            style=ft.ButtonStyle(
                                bgcolor="#F5A623",
                                shape=ft.RoundedRectangleBorder(radius=14),
                                padding=ft.Padding.symmetric(vertical=18),
                                elevation=0,
                            ),
                            width=float("inf"),
                            on_click=on_save,
                        ),

                        ft.Container(height=30),
                    ],
                    spacing=0,
                ),
                padding=ft.Padding.symmetric(horizontal=20, vertical=12),
            )
        ],
    )