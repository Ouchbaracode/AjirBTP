import flet as ft
from datetime import datetime, timedelta
from db import UserService, EquipmentService, RentalService, ActivityService
from session import SessionManager


# ── Activity type → icon mapping ────────────────────────────────────────────
ACTIVITY_STYLE = {
    "rental":      {"icon": ft.Icons.RECEIPT,        "icon_color": "#42A5F5", "bg_color": "#E3F2FD"},
    "return":      {"icon": ft.Icons.CHECK_CIRCLE,    "icon_color": "#66BB6A", "bg_color": "#E8F5E9"},
    "payment":     {"icon": ft.Icons.PAYMENTS,        "icon_color": "#42A5F5", "bg_color": "#E3F2FD"},
    "maintenance": {"icon": ft.Icons.BUILD,            "icon_color": "#FFA726", "bg_color": "#FFF3E0"},
    "overdue":     {"icon": ft.Icons.ERROR_OUTLINE,    "icon_color": "#EF5350", "bg_color": "#FFEBEE"},
}
DEFAULT_STYLE = {"icon": ft.Icons.INFO_OUTLINE, "icon_color": "#9E9E9E", "bg_color": "#F5F5F5"}


def _get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Bonjour"
    elif hour < 18:
        return "Bon après-midi"
    return "Bonsoir"


def _load_dashboard_data():
    """Fetch live data from Firestore and compute dashboard stats."""
    user = UserService.get_user(SessionManager.get_user_id()) or {}
    equipment = EquipmentService.get_equipment_by_owner(SessionManager.get_user_id())
    rentals = RentalService.get_rentals_by_owner(SessionManager.get_user_id())
    activities = ActivityService.get_activities_by_owner(SessionManager.get_user_id(), limit=5)

    active_count = sum(1 for r in rentals if r.get("status") == "Active")
    late_count = sum(1 for r in rentals if r.get("status") == "Late")
    available_count = sum(1 for eq in equipment if eq.get("status") == "Available")
    
    # Calculate revenue from all rentals except cancelled ones
    mtd_revenue = sum(r.get("total", 0) for r in rentals if r.get("status") != "Cancelled")

    return {
        "user": {
            "name": user.get("full_name", "Utilisateur"),
            "greeting": _get_greeting(),
        },
        "overview": {
            "active_rentals": active_count,
            "late_returns": late_count,
            "mtd_revenue": mtd_revenue,
            "revenue_change": 0,
            "available_now": available_count,
        },
        "latest_activity": activities,
    }

def create_header(page, user_name, greeting="Good morning"):
    """Create dashboard header with greeting and user actions"""
    return ft.Container(
        content=ft.Row(
            [
                ft.Column(
                    [
                        ft.Text(
                            f"{greeting},",
                            size=13,
                            color="#7F8C8D",
                        ),
                        ft.Text(
                            user_name,
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color="#2C3E50",
                        ),
                    ],
                    spacing=0,
                ),
                ft.Row(
                    [
                        ft.IconButton(
                            icon=ft.Icons.NOTIFICATIONS_OUTLINED,
                            icon_size=20,
                            icon_color="#4A4A4A",
                            on_click=lambda e: page.show_dialog(ft.SnackBar(ft.Text("No new notifications"), bgcolor="#2C3E50")),
                        ),
                        ft.Container(
                            content=ft.Icon(
                                ft.Icons.PERSON,
                                size=20,
                                color="#F5A623",
                            ),
                            width=40,
                            height=40,
                            bgcolor="#FFE8CC",
                            border_radius=20,
                            alignment=ft.Alignment.CENTER,
                            on_click=lambda _: page.go("/profile"),
                        ),
                    ],
                    spacing=10,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=ft.Padding.only(left=16, right=16, top=15, bottom=10),
    )

def create_bottom_nav_bar(page, current_index=0):
    """Create bottom navigation bar with consistent styling"""
    def on_nav_change(e):
        selected = e.control.selected_index
        if selected == 0:
            page.go("/dashboard")
        elif selected == 1:
            page.go("/inventory")
        elif selected == 2:
            # Handle FAB action
            page.go("/add-rental")
        elif selected == 3:
            page.go("/customers")
        elif selected == 4:
            page.go("/rentals")
        page.update()
    
    return ft.NavigationBar(
        selected_index=current_index,
        on_change=on_nav_change,
        height=70,
        bgcolor="#FFFFFF",
        indicator_color="#F5A623",
        destinations=[
            ft.NavigationBarDestination(
                icon=ft.Icons.DASHBOARD,
                selected_icon=ft.Icons.DASHBOARD,
                label="Dashboard",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.CONSTRUCTION,
                selected_icon=ft.Icons.CONSTRUCTION, 
                label="Inventory", 
            ),
            ft.NavigationBarDestination(
                icon=ft.Container(
                    content=ft.Icon(
                        ft.Icons.ADD,
                        size=24,
                        color="#2C3E50",
                    ),
                    width=50,
                    height=50,
                    bgcolor="#F5A623",
                    border_radius=25,
                    alignment=ft.Alignment.CENTER,
                    margin=ft.Margin.only(bottom=8),
                ),
                label="",
            ), 
            ft.NavigationBarDestination(
                icon=ft.Icons.PEOPLE_OUTLINE,
                selected_icon=ft.Icons.PEOPLE,
                label="Customers",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.FORMAT_LIST_BULLETED_ROUNDED,
                selected_icon=ft.Icons.FORMAT_LIST_BULLETED_ROUNDED,
                label="Rentals",
            ),
        ], 
    )

def DashboardView(page: ft.Page, data=None):
    if data is None:
        data = _load_dashboard_data()
    
    def create_stat_card(icon, icon_bg, value, label, badge=None):
        """Create overview stat card"""
        card_content = [
            ft.Container(
                content=ft.Icon(icon, size=18, color="#4A4A4A"),
                width=30,
                height=35, 
                bgcolor=icon_bg,
                border_radius=10,
                alignment=ft.Alignment.CENTER,
            ),
            ft.Container(height=4),
        ]
        
        # Add badge if provided
        value_row = [
            ft.Text(
                str(value),
                size=22,
                weight=ft.FontWeight.BOLD,
                color="#2C3E50",
            ),
        ]
        
        if badge:
            value_row.append(
                ft.Container(
                    content=ft.Text(
                        badge,
                        size=10,
                        weight=ft.FontWeight.BOLD,
                        color="#2C3E50",
                    ),
                    bgcolor="#F5A623",
                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    border_radius=10,
                    margin=ft.Margin.only(left=6),
                )
            )
        
        card_content.append(
            ft.Row(value_row, spacing=0, alignment=ft.MainAxisAlignment.START)
        )
        
        card_content.append(
            ft.Text(
                label,
                size=12,
                color="#7F8C8D",
            )
        )
        
        return ft.Container(
            content=ft.Column(
                card_content,
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            bgcolor="#FFFFFF",
            border_radius=14,
            padding=10,
            width=175,
            height=130,
        )
    
    def create_revenue_card(revenue, change_percent):
        """Create MTD revenue card with percentage change"""
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Icon(ft.Icons.MONEY, size=22, color="#66BB6A"),
                        width=35,
                        height=35,
                        bgcolor="#E8F5E9",
                        border_radius=10,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Container(height=8),
                    ft.Row(
                        [
                            ft.Text(
                                f"DH{revenue/1000:.1f}k",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color="#2C3E50",
                            ),
                            ft.Container(
                                content=ft.Row(
                                    [
                                        ft.Icon(
                                            ft.Icons.TRENDING_UP,
                                            size=12,
                                            color="#66BB6A",
                                        ),
                                        ft.Text(
                                            f"{change_percent}%",
                                            size=11,
                                            weight=ft.FontWeight.BOLD,
                                            color="#66BB6A",
                                        ),
                                    ],
                                    spacing=2,
                                ),
                                bgcolor="#E8F5E9",
                                padding=ft.Padding.symmetric(horizontal=6, vertical=3),
                                border_radius=10,
                            ),
                        ],
                        spacing=6,
                    ),
                    ft.Text(
                        "MTD Revenue",
                        size=12,
                        color="#7F8C8D",
                    ),
                ],
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            bgcolor="#FFFFFF",
            border_radius=14,
            padding=10,
            width=175,
            height=130,
        )
    
    def create_quick_action(icon, label, color, on_click):
        """Create quick action button"""
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Icon(icon, size=22, color=color if color != "#F5A623" else "#2C3E50"),
                        width=52,
                        height=52,
                        bgcolor=color,
                        border_radius=26,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Text(
                        label,
                        size=11,
                        color="#2C3E50",
                        text_align=ft.TextAlign.CENTER,
                        weight=ft.FontWeight.W_500,
                    ),
                ],
                spacing=6,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            on_click=on_click,
        )
    
    def create_activity_item(activity):
        """Create activity list item from Firestore data."""
        act_type = activity.get("activity_type", "")
        style = ACTIVITY_STYLE.get(act_type, DEFAULT_STYLE)

        main_row = [
            ft.Container(
                content=ft.Icon(
                    style["icon"],
                    size=20,
                    color=style["icon_color"],
                ),
                width=45,
                height=45,
                bgcolor=style["bg_color"],
                border_radius=10,
                alignment=ft.Alignment.CENTER,
            ),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            activity.get("title", ""),
                            size=13,
                            weight=ft.FontWeight.W_600,
                            color="#2C3E50",
                        ),
                        ft.Text(
                            activity.get("subtitle", ""),
                            size=11,
                            color="#7F8C8D",
                        ),
                    ],
                    spacing=2,
                ),
                expand=True,
            ),
        ]
        
        # Add status badge if present
        act_status = activity.get("status")
        if act_status:
            main_row.append(
                ft.Container(
                    content=ft.Text(
                        act_status,
                        size=10,
                        weight=ft.FontWeight.BOLD,
                        color="#EF5350",
                    ),
                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                    bgcolor="#FFEBEE",
                    border_radius=10,
                )
            )
        
        return ft.Container(
            content=ft.Row(
                main_row,
                spacing=10,
            ),
            bgcolor="#FFFFFF",
            border_radius=10,
            padding=12,
            margin=ft.Margin.only(bottom=6),
        )
    
    return ft.View(
        route="/dashboard",
        controls=[
            ft.Column(
                [
                    # Header
                    create_header(page, data["user"]["name"], data["user"]["greeting"]),
                    
                    # Scrollable Content
                    ft.Column(
                        [
                            # Overview section
                            ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Text(
                                            "Overview",
                                            size=18,
                                            weight=ft.FontWeight.BOLD,
                                            color="#2C3E50",
                                        ),
                                        ft.Container(height=12),
                                        # First row of stats
                                        ft.Row(
                                            [
                                                create_stat_card(
                                                    ft.Icons.PEOPLE_OUTLINE,
                                                    "#E3F2FD",
                                                    data["overview"]["active_rentals"],
                                                    "Active Rentals",
                                                ),
                                                create_stat_card(
                                                    ft.Icons.WARNING_AMBER_OUTLINED,
                                                    "#FFF3E0",
                                                    data["overview"]["late_returns"],
                                                    "Late Returns",
                                                    badge="ACTION",
                                                ),
                                            ],
                                            spacing=10,
                                            scroll=ft.ScrollMode.AUTO,
                                        ),
                                        ft.Container(height=10),
                                        # Second row of stats
                                        ft.Row(
                                            [
                                                create_revenue_card(
                                                    data["overview"]["mtd_revenue"],
                                                    data["overview"]["revenue_change"],
                                                ),
                                                create_stat_card(
                                                    ft.Icons.INVENTORY_2_OUTLINED,
                                                    "#F3E5F5",
                                                    data["overview"]["available_now"],
                                                    "Available Now",
                                                ),
                                            ],
                                            spacing=10,
                                            scroll=ft.ScrollMode.AUTO,
                                        ),
                                    ],
                                ),
                                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                            ),
                            
                            # Quick Actions section
                            ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Text(
                                            "Quick Actions",
                                            size=18,
                                            weight=ft.FontWeight.BOLD,
                                            color="#2C3E50",
                                        ),
                                        ft.Container(height=12),
                                        ft.Row(
                                            [
                                                create_quick_action(
                                                    ft.Icons.ADD,
                                                    "New Rental",
                                                    "#F5A623",
                                                    lambda e: page.go("/add-rental"),
                                                ),
                                                create_quick_action(
                                                    ft.Icons.FACT_CHECK_OUTLINED,
                                                    "Check-in",
                                                    "#F5A623",
                                                    lambda e: page.go("/rentals"),
                                                ),
                                                create_quick_action(
                                                    ft.Icons.BUILD_OUTLINED,
                                                    "Service",
                                                    "#F5A623",
                                                    lambda e: page.go("/inventory"),
                                                ),
                                                create_quick_action(
                                                    ft.Icons.GRID_VIEW_OUTLINED,
                                                    "Inventory",
                                                    "#F5A623",
                                                    lambda e: page.go("/inventory"),
                                                ),
                                            ],
                                            spacing=12,
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                        ),
                                    ],
                                ),
                                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                            ),
                            
                            # Latest Activity section
                            ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Row(
                                            [
                                                ft.Text(
                                                    "Latest Activity",
                                                    size=18,
                                                    weight=ft.FontWeight.BOLD,
                                                    color="#2C3E50",
                                                ),
                                                ft.TextButton(
                                                    "View All",
                                                    style=ft.ButtonStyle(
                                                        color="#F5A623",
                                                    ),
                                                    on_click=lambda e: page.go("/rentals"),
                                                ),
                                            ],
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                        ),
                                        ft.Container(height=8),
                                        ft.Column(
                                            [create_activity_item(activity) for activity in data["latest_activity"]],
                                            spacing=0,
                                        ),
                                    ],
                                ),
                                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                            ),
                            
                            # Bottom padding for navigation bar
                            ft.Container(height=20),
                        ],
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                        spacing=0,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
        ],
        bgcolor="#F5F5F5",
        bottom_appbar=create_bottom_nav_bar(page, current_index=0),
    )