import flet as ft
from views.dashboard_view import create_bottom_nav_bar
from db import UserService
from session import SessionManager


def ProfileView(page: ft.Page):

    # ── load user from Firestore ──────────────
    _user = UserService.get_user(SessionManager.get_user_id()) or {}
    _name = _user.get("full_name", "User")
    _role = _user.get("role", "Member")
    _membership = _user.get("membership", "MEMBER").upper()
    
    def create_header():
        return ft.Container(
            content=ft.Row(
                [
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK_IOS_NEW,
                        icon_size=20,
                        icon_color="#2C3E50",
                        on_click=lambda _: page.go("/dashboard"),
                    ),
                    ft.Text(
                        "My Profile",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color="#2C3E50",
                    ),
                    # Spacer to balance the back button for visual centering
                    ft.Container(width=40),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.only(left=8, right=16, top=15, bottom=10),
            bgcolor=ft.Colors.TRANSPARENT,
        )

    def create_profile_card():
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.PERSON,
                            size=40,
                            color="#F5A623",
                        ),
                        width=80,
                        height=80,
                        bgcolor="#FFE8CC",
                        border_radius=40,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Container(width=10),
                    ft.Column(
                        [
                            ft.Text(
                                _name,
                                size=22,
                                weight=ft.FontWeight.BOLD,
                                color="#2C3E50",
                            ),
                            ft.Text(
                                _role,
                                size=14,
                                color="#7F8C8D",
                            ),
                            ft.Container(height=5),
                            ft.Container(
                                content=ft.Text(
                                    _membership,
                                    size=10,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF",
                                ),
                                bgcolor="#F5A623",
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                border_radius=10,
                            ),
                        ],
                        spacing=2,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER, # Center content horizontally? Or Start? Let's try Start
            ),
            padding=ft.Padding.symmetric(vertical=20),
            alignment=ft.Alignment.CENTER,
        )
    
    def create_section_title(title):
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=20, vertical=10),
            content=ft.Text(
                title,
                size=16,
                weight=ft.FontWeight.BOLD,
                color="#2C3E50",
            ),
        )

    def create_option_item(icon, label, on_click=None, is_destructive=False):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(
                            icon,
                            size=22,
                            color="#EF5350" if is_destructive else "#4A4A4A",
                        ),
                        width=40,
                        height=40,
                        bgcolor="#FFEBEE" if is_destructive else "#F5F5F5",
                        border_radius=10,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Container(width=15),
                    ft.Text(
                        label,
                        size=16,
                        color="#EF5350" if is_destructive else "#2C3E50",
                        weight=ft.FontWeight.W_500,
                    ),
                    ft.Container(width=15),
                    ft.Icon(
                        ft.Icons.ARROW_FORWARD_IOS,
                        size=14,
                        color="#EF5350" if is_destructive else "#B0B0B0",
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding.symmetric(horizontal=20, vertical=12),
            on_click=on_click,
            ink=True,
        )

    def open_edit_profile():
        uid = SessionManager.get_user_id()
        name_field = ft.TextField(
            value=_name,
            label="Full Name",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        biz_field = ft.TextField(
            value=_user.get("business_name", ""),
            label="Business Name",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )

        def save_profile(e):
            if not name_field.value:
                name_field.error_text = "Required"
                page.update()
                return
            try:
                UserService.update_user(
                    uid,
                    full_name=name_field.value,
                    business_name=biz_field.value or "",
                )
                page.pop_dialog()
                page.show_dialog(ft.SnackBar(ft.Text("Profile updated!"), bgcolor="#4CAF50"))
                page.go("/profile")
            except Exception as ex:
                page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

        def cancel_edit(e):
            page.pop_dialog()

        dlg = ft.AlertDialog(
            title=ft.Text("Edit Profile", weight=ft.FontWeight.BOLD, color="#2C3E50"),
            content=ft.Column(
                [
                    name_field,
                    ft.Container(height=10),
                    biz_field,
                ],
                spacing=0,
                tight=True,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=cancel_edit),
                ft.ElevatedButton(
                    "Save",
                    style=ft.ButtonStyle(
                        bgcolor="#F5A623",
                        color="#2C3E50",
                        shape=ft.RoundedRectangleBorder(radius=8),
                    ),
                    on_click=save_profile,
                ),
            ],
        )
        page.show_dialog(dlg)

    return ft.View(
        route="/profile",
        bgcolor="#F5F5F5",
        scroll=ft.ScrollMode.HIDDEN,
        controls=[
            ft.Column(
                [
                    create_header(),
                    
                    ft.Container(
                        content=ft.Column(
                            [
                                create_profile_card(),
                                ft.Divider(height=1, color="#E0E0E0"),
                                
                                create_section_title("Account"),
                                create_option_item(ft.Icons.PERSON_OUTLINE, "Edit Profile", lambda _: open_edit_profile()),
                                create_option_item(ft.Icons.NOTIFICATIONS_OUTLINED, "Notifications", lambda _: page.show_dialog(ft.SnackBar(ft.Text("Notification settings coming soon"), bgcolor="#2C3E50"))),
                                create_option_item(ft.Icons.PAYMENT_OUTLINED, "Payment Methods", lambda _: page.show_dialog(ft.SnackBar(ft.Text("Payment methods coming soon"), bgcolor="#2C3E50"))),
                                
                                ft.Divider(height=1, color="#E0E0E0"),
                                
                                create_section_title("Support"),
                                create_option_item(ft.Icons.SETTINGS_OUTLINED, "Settings", lambda _: page.show_dialog(ft.SnackBar(ft.Text("Settings coming soon"), bgcolor="#2C3E50"))),
                                create_option_item(ft.Icons.HELP_OUTLINE, "Help & Support", lambda _: page.show_dialog(ft.SnackBar(ft.Text("Contact: support@ajirbtp.com"), bgcolor="#2C3E50"))),
                                
                                ft.Divider(height=1, color="#E0E0E0"),
                                ft.Container(height=10),
                                create_option_item(ft.Icons.LOGOUT, "Log Out", lambda _: page.go("/login"), is_destructive=True),
                                
                                ft.Container(height=20),
                            ],
                            spacing=0,
                        ),
                        bgcolor="#FFFFFF",
                        border_radius=ft.border_radius.only(top_left=30, top_right=30),
                        expand=True, 
                    ),
                ],
                expand=True,
                spacing=0,
            ),
        ],
        # We can add the bottom nav bar here too for consistency, even if technically "Profile" might not be a tab.
        # But if the user navigates "Back", it goes to Dashboard.
        # Let's keep it clean without bottom nav, or with it? 
        # The design prompt asked for "based on existing patteren". existing pattern has bottom nav.
        # Let's add it but maybe with no selection or custom selection?
        # create_bottom_nav_bar takes current_index. Profile isn't one of them (0-4).
        # Use index -1 or loop it?
        # If I leave it out, the "View" height will take full screen.
        bottom_appbar=create_bottom_nav_bar(page, current_index=None) 
    )