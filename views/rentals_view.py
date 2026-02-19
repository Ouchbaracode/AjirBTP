import flet as ft
from datetime import datetime
from views.dashboard_view import create_bottom_nav_bar 
from views.components import create_app_bar
from db import RentalService
from session import SessionManager

# ─── Design Tokens ────────────────────────────────────────────────────────────
GOLD        = "#F5A623"
BLACK       = "#1A1A1A"
WHITE       = "#FFFFFF"
BG          = "#F5F3EE"
CARD_BG     = "#FFFFFF"
BORDER      = "#E0E0E0"
LABEL_CLR   = "#888888"
SECTION_CLR = "#888888"
RED         = "#E53935"
RED_LIGHT   = "#FFEBEE"
GREEN       = "#43A047"
GREEN_LIGHT = "#E8F5E9"
GOLD_LIGHT  = "#FFF8E1"


# ─── Load from Firestore ──────────────────────────────────────────────────────
def _fmt_date(d):
    if isinstance(d, datetime):
        return d.strftime("%b %d")
    return str(d) if d else ""


def _load_rentals():
    """Fetch active/late rentals from Firestore and map to card dicts."""
    raw = RentalService.get_active_rentals(SessionManager.get_user_id())
    items = []
    today = datetime.now().astimezone()
    for r in raw:
        start = r.get("start_date", today)
        end   = r.get("end_date", today)
        if isinstance(start, datetime) and isinstance(end, datetime):
            days_left = (end - today).days
        else:
            days_left = 0
        eq_names = r.get("equipment_names") or []
        items.append({
            "id": r.get("rental_id", r.get("id", "")),
            "name": eq_names[0] if eq_names else "Equipment",
            "customer": r.get("customer_name", ""),
            "due": _fmt_date(end),
            "range": f"{_fmt_date(start)} - {_fmt_date(end)}",
            "days_left": days_left,
            "status": r.get("status", "Active"),
            "image": r.get("image") or "https://placehold.co/600x400?text=No+Image",
            "section": r.get("section", "in_progress"),
        })
    return items


def _compute_stats(rentals):
    return {
        "active": sum(1 for r in rentals if r["status"] == "Active"),
        "late":   sum(1 for r in rentals if r["status"] == "Late"),
    }


FILTERS = ["All Rentals", "Due Today", "Late", "Pending"]


# ══════════════════════════════════════════════════════════════════════════════
#  ACTIVE RENTALS VIEW
# ══════════════════════════════════════════════════════════════════════════════

def ActiveRentalsView(page: ft.Page) -> ft.View:

    # ── State ─────────────────────────────────────────────────────────────────
    all_rentals = _load_rentals()
    STATS = _compute_stats(all_rentals)
    active_filter = {"value": "All Rentals"}

    # ── Refs ──────────────────────────────────────────────────────────────────
    filter_row_ref  = ft.Ref[ft.Row]()
    rental_list_ref = ft.Ref[ft.Column]()
    search_ref      = ft.Ref[ft.TextField]()

    # ── Quick Return helper ────────────────────────────────────────────────────
    def do_quick_return(rental: dict):
        try:
            RentalService.update_rental(rental["id"], status="Returned", section="completed")
            
            # Log activity
            from db import ActivityService
            from session import SessionManager
            ActivityService.create_activity(
                activity_type="return",
                title="Item Returned",
                subtitle=f"{rental['name']} returned by {rental['customer']}",
                owner_uid=SessionManager.get_user_id(),
                status="Completed"
            )

            # Remove from local list
            all_rentals[:] = [r for r in all_rentals if r["id"] != rental["id"]]
            rebuild_list()
            page.show_dialog(ft.SnackBar(
                ft.Text(f"✓ {rental['name']} returned!"),
                bgcolor="#4CAF50",
            ))
        except Exception as ex:
            page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

    # ── Helpers ───────────────────────────────────────────────────────────────
    def section_label(title: str) -> ft.Container:
        return ft.Container(
            content=ft.Text(
                title,
                size=12,
                weight=ft.FontWeight.W_700,
                color=SECTION_CLR,
            ),
            margin=ft.Margin.only(top=8, bottom=4),
        )

    def status_badge(status: str) -> ft.Container:
        is_late   = status == "Late"
        bg_color  = RED_LIGHT  if is_late else GREEN_LIGHT
        txt_color = RED        if is_late else GREEN
        return ft.Container(
            content=ft.Text(status, size=11, color=txt_color, weight=ft.FontWeight.W_700),
            bgcolor=bg_color,
            border_radius=ft.border_radius.all(6),
            padding=ft.padding.symmetric(horizontal=8, vertical=3),
        )

    # ── Filter chips ──────────────────────────────────────────────────────────
    def build_filter_chip(label: str) -> ft.Container:
        selected = label == active_filter["value"]
        return ft.Container(
            content=ft.Text(
                label,
                size=13,
                color=BLACK if selected else LABEL_CLR,
                weight=ft.FontWeight.W_700 if selected else ft.FontWeight.W_500,
            ),
            bgcolor=GOLD if selected else WHITE,
            border_radius=ft.border_radius.all(20),
            border=ft.border.all(1, BORDER if not selected else GOLD),
            padding=ft.padding.symmetric(horizontal=16, vertical=8),
            on_click=lambda _, lbl=label: on_filter_tap(lbl),
            ink=True,
        )

    def on_filter_tap(label: str):
        active_filter["value"] = label
        # Rebuild filter row
        filter_row_ref.current.controls = [build_filter_chip(f) for f in FILTERS]
        filter_row_ref.current.update()
        rebuild_list()

    # ── Stat card ─────────────────────────────────────────────────────────────
    def stat_card(icon: str, icon_bg: str, icon_color: str, label: str, value: int) -> ft.Container:
        return ft.Container(
            expand=True,
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, color=icon_color, size=20),
                        bgcolor=icon_bg,
                        width=44, height=44,
                        border_radius=ft.border_radius.all(22),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(label, size=12, color=LABEL_CLR),
                            ft.Text(str(value), size=22, color=BLACK, weight=ft.FontWeight.W_800),
                        ],
                        spacing=0,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=CARD_BG,
            border_radius=ft.border_radius.all(14),
            border=ft.border.all(1, BORDER),
            padding=ft.padding.symmetric(horizontal=16, vertical=14),
        )

    # ── "Due Attention" card (red accent) ─────────────────────────────────────
    def due_attention_card(rental: dict) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Image(
                                    src=rental["image"],
                                    width=72, height=72,
                                    fit=ft.BoxFit.COVER,
                                    border_radius=ft.border_radius.all(10),
                                ),
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(
                                                rental["name"],
                                                size=15,
                                                color=BLACK,
                                                weight=ft.FontWeight.W_700,
                                                expand=True,
                                            ),
                                            status_badge(rental["status"]),
                                        ],
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=6,
                                    ),
                                    ft.Text(rental["customer"], size=13, color=LABEL_CLR),
                                    ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.CALENDAR_TODAY_OUTLINED, size=14, color=RED),
                                            ft.Text(
                                                f"Due: {rental['due']}",
                                                size=13,
                                                color=RED,
                                                weight=ft.FontWeight.W_600,
                                            ),
                                            ft.Text("·", size=13, color=LABEL_CLR),
                                            ft.Text(f"ID: #{rental['id']}", size=13, color=LABEL_CLR),
                                        ],
                                        spacing=4,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Container(height=12),
                    ft.Row(
                        controls=[
                            ft.Container(
                                expand=True,
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.PHONE_OUTLINED, size=16, color=RED),
                                        ft.Text("Contact", size=14, color=RED, weight=ft.FontWeight.W_600),
                                    ],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    spacing=6,
                                ),
                                bgcolor=RED_LIGHT,
                                border_radius=ft.border_radius.all(10),
                                padding=ft.padding.symmetric(horizontal=12, vertical=12),
                                on_click=lambda _, r=rental: page.show_dialog(
                                     ft.SnackBar(ft.Text(f"📞 Contact: {r['customer']}"), bgcolor="#1565C0")
                                 ),
                                ink=True,
                            ),
                            ft.Container(
                                expand=True,
                                content=ft.Row(
                                    controls=[
                                        ft.Text("Quick Return", size=14, color=BLACK, weight=ft.FontWeight.W_700),
                                    ],
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                                bgcolor=GOLD,
                                border_radius=ft.border_radius.all(10),
                                padding=ft.padding.symmetric(horizontal=12, vertical=12),
                                on_click=lambda _, r=rental: do_quick_return(r),
                                ink=True,
                                shadow=ft.BoxShadow(
                                    blur_radius=10,
                                    color=ft.Colors.with_opacity(0.25, GOLD),
                                    offset=ft.Offset(0, 4),
                                ),
                            ),
                        ],
                        spacing=10,
                    ),
                ],
                spacing=0,
            ),
            bgcolor=CARD_BG,
            border_radius=ft.border_radius.all(16),
            border=ft.border.only(
                left=ft.BorderSide(4, RED),
                top=ft.BorderSide(1, BORDER),
                right=ft.BorderSide(1, BORDER),
                bottom=ft.BorderSide(1, BORDER),
            ),
            padding=ft.padding.symmetric(horizontal=16, vertical=16),
        )

    # ── "In Progress" card ────────────────────────────────────────────────────
    def in_progress_card(rental: dict) -> ft.Container:
        days = rental["days_left"]
        days_label = f"({days} day{'s' if days != 1 else ''} left)" if days > 0 else "(Overdue)"
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Image(
                                    src=rental["image"],
                                    width=64, height=64,
                                    fit=ft.BoxFit.COVER,
                                    border_radius=ft.border_radius.all(10),
                                ),
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(
                                                rental["name"],
                                                size=14,
                                                color=BLACK,
                                                weight=ft.FontWeight.W_700,
                                                expand=True,
                                                overflow=ft.TextOverflow.ELLIPSIS,
                                                max_lines=1,
                                            ),
                                            status_badge(rental["status"]),
                                        ],
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=6,
                                    ),
                                    ft.Text(rental["customer"], size=12, color=LABEL_CLR),
                                    ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.SCHEDULE_OUTLINED, size=13, color=LABEL_CLR),
                                            ft.Text(
                                                f"{rental['range']} {days_label}",
                                                size=12,
                                                color=LABEL_CLR,
                                            ),
                                        ],
                                        spacing=4,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color="#F0F0F0"),
                    ft.Row(
                        controls=[
                            ft.TextButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Text("Return Item", size=13, color=GOLD, weight=ft.FontWeight.W_600),
                                        ft.Icon(ft.Icons.ARROW_FORWARD, size=14, color=GOLD),
                                    ],
                                    spacing=4,
                                ),
                                on_click=lambda _, r=rental: do_quick_return(r),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.END,
                    ),
                ],
                spacing=10,
            ),
            bgcolor=CARD_BG,
            border_radius=ft.border_radius.all(16),
            border=ft.border.all(1, BORDER),
            padding=ft.padding.symmetric(horizontal=16, vertical=14),
        )

    # ── Rental list builder ───────────────────────────────────────────────────
    def filtered_rentals() -> list[dict]:
        f = active_filter["value"]
        q = search_ref.current.value.lower() if search_ref.current else ""
        result = all_rentals
        if f == "Due Today":
            result = [r for r in all_rentals if r["days_left"] == 0]
        elif f == "Late":
            result = [r for r in all_rentals if r["status"] == "Late"]
        elif f == "Pending":
            result = [r for r in all_rentals if r.get("status") == "Pending"]
        if q:
            result = [r for r in result if q in r["name"].lower() or q in r["customer"].lower()]
        return result

    def rebuild_list(*_):
        col = rental_list_ref.current
        if col is None:
            return
        col.controls.clear()
        rentals = filtered_rentals()
        due  = [r for r in rentals if r["section"] == "due_attention"]
        prog = [r for r in rentals if r["section"] == "in_progress"]

        if due:
            col.controls.append(section_label("DUE ATTENTION"))
            for r in due:
                col.controls.append(due_attention_card(r))
                col.controls.append(ft.Container(height=10))

        if prog:
            col.controls.append(section_label("IN PROGRESS"))
            for r in prog:
                col.controls.append(in_progress_card(r))
                col.controls.append(ft.Container(height=10))

        col.update()

    # ── Initial rental list ───────────────────────────────────────────────────
    def initial_rental_controls() -> list:
        controls = []
        due  = [r for r in all_rentals if r["section"] == "due_attention"]
        prog = [r for r in all_rentals if r["section"] == "in_progress"]
        if due:
            controls.append(section_label("DUE ATTENTION"))
            for r in due:
                controls.append(due_attention_card(r))
                controls.append(ft.Container(height=10))
        if prog:
            controls.append(section_label("IN PROGRESS"))
            for r in prog:
                controls.append(in_progress_card(r))
                controls.append(ft.Container(height=10))
        return controls

    # ── Search bar ────────────────────────────────────────────────────────────
    search_bar = ft.TextField(
        ref=search_ref,
        hint_text="Search equipment or customer...",
        prefix_icon=ft.Icons.SEARCH,
        border_radius=14,
        bgcolor=WHITE,
        border_color=BORDER,
        focused_border_color=GOLD,
        hint_style=ft.TextStyle(color="#BBBBBB", size=14),
        text_style=ft.TextStyle(color=BLACK, size=14),
        content_padding=ft.padding.symmetric(horizontal=16, vertical=14),
        on_change=rebuild_list,
    )

    # ── Filter row ────────────────────────────────────────────────────────────
    filter_row = ft.Row(
        ref=filter_row_ref,
        controls=[build_filter_chip(f) for f in FILTERS],
        scroll=ft.ScrollMode.AUTO,
        spacing=8,
    )

    # ── Stat row ──────────────────────────────────────────────────────────────
    stats_row = ft.Row(
        controls=[
            stat_card(ft.Icons.CHECK_CIRCLE_OUTLINE, GREEN_LIGHT, GREEN, "Active", STATS["active"]),
            stat_card(ft.Icons.WARNING_AMBER_ROUNDED, RED_LIGHT,  RED,   "Late",   STATS["late"]),
        ],
        spacing=12,
    )

    # ── Rental list column ────────────────────────────────────────────────────
    rental_list = ft.Column(
        ref=rental_list_ref,
        controls=initial_rental_controls(),
        spacing=0,
    )

    # ── FAB ───────────────────────────────────────────────────────────────────
    fab = ft.FloatingActionButton(
        content=ft.Icon(ft.Icons.ADD, color=BLACK, size=24),
        bgcolor=GOLD,
        shape=ft.CircleBorder(),
        on_click=lambda _: page.go("/add-rental"),
    )

    # ── Scrollable body ───────────────────────────────────────────────────────
    # ── Fixed Header (Search & Filters) ───────────────────────────────────────
    header_content = ft.Column(
        controls=[
            # Subtitle (optional, keeping it for context below AppBar)
            ft.Container(
                padding=ft.padding.only(bottom=10),
                content=ft.Text(
                    "Manage ongoing equipment leases",
                    size=13,
                    color=LABEL_CLR,
                ),
            ),
            # Search
            search_bar,
            ft.Container(height=14),

            # Filter chips
            filter_row,
            ft.Container(height=14),
        ],
        spacing=0,
    )

    # ── Scrollable Body ───────────────────────────────────────────────────────
    content_area = ft.Column(
        controls=[
            # Stats
            stats_row,
            ft.Container(height=6),

            # Rental cards
            rental_list,
            ft.Container(height=80),  # padding for FAB
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=0,
    )
    
    # ── Actions ───────────────────────────────────────────────────────────────
    app_bar_action = ft.Container(
        content=ft.Icon(ft.Icons.NOTIFICATIONS_OUTLINED, color=BLACK, size=22),
        width=40, height=40,
        alignment=ft.Alignment.CENTER,
        on_click=lambda _: print("Notifications"),
        margin=ft.margin.only(right=10),
        border_radius=20,
        ink=True,
    )

    # ── ft.View ───────────────────────────────────────────────────────────────
    return ft.View(
        route="/rentals",
        bgcolor=BG,
        padding=ft.padding.symmetric(horizontal=16, vertical=16),
        floating_action_button=fab,
        appbar=create_app_bar(
            title="Active Rentals",
            actions=[app_bar_action]
        ),
        controls=[
            header_content,
            content_area
        ],
        bottom_appbar=create_bottom_nav_bar(page, 4)
    )