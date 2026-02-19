import flet as ft
from views.components import create_app_bar
from views.dashboard_view import create_bottom_nav_bar 
from db import CustomerService
from session import SessionManager

# ─────────────────────────────────────────────
#  Load customers from Firestore
# ─────────────────────────────────────────────
_PALETTE = [
    {"bg": "#E3F2FD", "color": "#1565C0"},
    {"bg": "#FFF3E0", "color": "#E65100"},
    {"bg": "#E8F5E9", "color": "#2E7D32"},
    {"bg": "#FCE4EC", "color": "#880E4F"},
    {"bg": "#EDE7F6", "color": "#4527A0"},
    {"bg": "#F5F5F5", "color": "#757575"},
]


def _load_customers():
    """Fetch customers from Firestore, split into recently_active / directory."""
    raw = CustomerService.get_customers_by_owner(SessionManager.get_user_id())
    recently_active = []
    directory = []
    for idx, c in enumerate(raw):
        pal = _PALETTE[idx % len(_PALETTE)]
        initials = c.get("initials") or "".join(w[0] for w in c.get("company_name", "?").split()[:2]).upper()
        addr = c.get("address") or {}
        location = f"{addr.get('street', '')} {addr.get('city', '')}".strip() or c.get("company_name", "")
        item = {
            "id": c.get("id", ""),
            "initials": initials,
            "initials_bg": pal["bg"],
            "initials_color": pal["color"],
            "avatar": c.get("avatar") or None,
            "name": c.get("company_name") or c.get("full_name", ""),
            "full_name": c.get("full_name", ""),
            "company_name": c.get("company_name", ""),
            "contact": f"{c.get('full_name', '')} \u2022 {c.get('contact_title', '')}" if c.get("contact_title") else c.get("full_name", ""),
            "location": location,
            "phone": c.get("phone", ""),
            "email": c.get("email", ""),
            "address": addr,
            "active_rentals": c.get("active_rentals", 0),
            "overdue_amount": c.get("overdue_amount", 0),
            "status": c.get("status", "good_standing"),
            "last_rental": None,
        }
        if item["status"] == "overdue":
            recently_active.append(item)
        else:
            directory.append(item)
    return {"recently_active": recently_active, "directory": directory}


FILTERS = ["All", "Active Rentals", "Outstanding Debt"]

STATUS_STYLE = {
    "good_standing": {"bg": "#E8F5E9", "color": "#2E7D32", "label": "Good Standing"},
    "paid":          {"bg": "#E8F5E9", "color": "#2E7D32", "label": "Paid"},
    "inactive":      {"bg": "#F5F5F5", "color": "#757575", "label": "Inactive"},
    "overdue":       {"bg": "#FFEBEE", "color": "#C62828", "label": "Overdue"},
}


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
def CustomerView(page: ft.Page):

    # ── state ──────────────────────────────────
    selected_filter = "All"
    search_query    = ""
    customers_data  = _load_customers()

    list_container = ft.Column(spacing=10, scroll=ft.ScrollMode.HIDDEN, expand=True)

    # ── avatar widget ──────────────────────────
    def avatar(item: dict, size: int = 52):
        if item.get("avatar"):
            return ft.Container(
                content=ft.Image(
                    src=item["avatar"],
                    width=size,
                    height=size,
                    fit=ft.BoxFit.COVER,
                    border_radius=ft.BorderRadius(size, size, size, size),
                    error_content=_initials_circle(item, size),
                ),
                width=size,
                height=size,
                border_radius=size,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            )
        return _initials_circle(item, size)

    def _initials_circle(item: dict, size: int):
        return ft.Container(
            content=ft.Text(
                item["initials"],
                size=size * 0.3,
                weight=ft.FontWeight.BOLD,
                color=item["initials_color"],
            ),
            width=size,
            height=size,
            bgcolor=item["initials_bg"],
            border_radius=size,
            alignment=ft.Alignment.CENTER,
        )

    # ── edit bottom sheet ──────────────────────
    def open_edit_sheet(item: dict):
        name_field = ft.TextField(
            value=item["full_name"],
            label="Full Name",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        company_field = ft.TextField(
            value=item["company_name"],
            label="Company Name",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        phone_field = ft.TextField(
            value=item["phone"],
            label="Phone",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            keyboard_type=ft.KeyboardType.PHONE,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        email_field = ft.TextField(
            value=item["email"],
            label="Email",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            keyboard_type=ft.KeyboardType.EMAIL,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )

        def on_save_edit(e):
            if not name_field.value:
                name_field.error_text = "Required"
                page.update()
                return
            try:
                CustomerService.update_customer(
                    item["id"],
                    full_name=name_field.value,
                    company_name=company_field.value or "",
                    phone=phone_field.value or "",
                    email=email_field.value or "",
                )
                nonlocal customers_data
                customers_data = _load_customers()
                rebuild_list()
                page. close(bs)
                page.show_dialog(ft.SnackBar(ft.Text("Customer updated!"), bgcolor="#4CAF50"))
            except Exception as ex:
                page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

        def on_delete(e):
            def confirm_delete(ev):
                page.pop_dialog()
                try:
                    CustomerService.delete_customer(item["id"])
                    nonlocal customers_data
                    customers_data = _load_customers()
                    rebuild_list()
                    page.pop_dialog()
                    page.show_dialog(ft.SnackBar(ft.Text("Customer deleted."), bgcolor="#E53935"))
                except Exception as ex:
                    page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

            def cancel_delete(ev):
                page.pop_dialog()

            dlg = ft.AlertDialog(
                title=ft.Text("Delete Customer?"),
                content=ft.Text(f"Delete \"{item['name']}\"? This cannot be undone."),
                actions=[
                    ft.TextButton("Cancel", on_click=cancel_delete),
                    ft.TextButton("Delete", style=ft.ButtonStyle(color="#E53935"), on_click=confirm_delete),
                ],
            )
            page.show_dialog(dlg)

        bs = ft.BottomSheet(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row([
                            ft.Text("Edit Customer", size=18, weight=ft.FontWeight.BOLD, color="#2C3E50"),
                            ft.IconButton(icon=ft.Icons.CLOSE, icon_color="#9E9E9E",
                                          on_click=lambda e: page.pop_dialog()),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Divider(height=1, color="#F0F0F0"),
                        ft.Container(height=8),
                        name_field,
                        ft.Container(height=10),
                        company_field,
                        ft.Container(height=10),
                        phone_field,
                        ft.Container(height=10),
                        email_field,
                        ft.Container(height=16),
                        ft.Row([
                            ft.ElevatedButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.DELETE_OUTLINE, size=16, color="#E53935"),
                                    ft.Text("Delete", size=14, color="#E53935"),
                                ], spacing=4, alignment=ft.MainAxisAlignment.CENTER),
                                style=ft.ButtonStyle(
                                    bgcolor="#FFEBEE",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    padding=ft.Padding.symmetric(vertical=14),
                                ),
                                expand=True,
                                on_click=on_delete,
                            ), 
                            ft.Container(width=10),
                            ft.ElevatedButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.SAVE_ALT_OUTLINED, size=16, color="#2C3E50"),
                                    ft.Text("Save", size=14, color="#2C3E50", weight=ft.FontWeight.BOLD),
                                ], spacing=4, alignment=ft.MainAxisAlignment.CENTER),
                                style=ft.ButtonStyle(
                                    bgcolor="#F5A623",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    padding=ft.Padding.symmetric(vertical=14),
                                ),
                                expand=True,
                                on_click=on_save_edit,
                            ),
                        ]),
                        ft.Container(height=10),
                    ],
                    spacing=0,
                    scroll=ft.ScrollMode.HIDDEN,
                ),
                padding=ft.Padding.symmetric(horizontal=20, vertical=16),
            ),
            open=True,
        )
        page.show_dialog(bs)

    # ── recently-active card ───────────────────
    def recently_active_card(item: dict):
        return ft.Container(
            content=ft.Column(
                [
                    # header row
                    ft.Row(
                        [
                            avatar(item, 48),
                            ft.Column(
                                [
                                    ft.Text(
                                        item["name"],
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Row(
                                        [
                                            ft.Icon(ft.Icons.LOCATION_ON_OUTLINED, size=13, color="#9E9E9E"),
                                            ft.Text(item["location"], size=12, color="#9E9E9E"),
                                        ],
                                        spacing=2,
                                    ),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Icon(ft.Icons.PHONE_OUTLINED, size=18, color="#1565C0"),
                                width=40,
                                height=40,
                                bgcolor="#E3F2FD",
                                border_radius=20,
                                alignment=ft.Alignment.CENTER,
                                on_click=lambda e, p=item["phone"]: page.show_dialog(
                                    ft.SnackBar(ft.Text(f"📞 {p}"), bgcolor="#1565C0")
                                ) if p else page.show_dialog(ft.SnackBar(ft.Text("No phone number"), bgcolor="#9E9E9E")),
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Container(height=12),
                    # stats row
                    ft.Row(
                        [
                            # active rentals chip
                            ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Text("Active Rentals", size=11, color="#7F8C8D"),
                                        ft.Row(
                                            [
                                                ft.Icon(ft.Icons.CONSTRUCTION, size=16, color="#F5A623"),
                                                ft.Text(
                                                    f"{item['active_rentals']} Items",
                                                    size=15,
                                                    weight=ft.FontWeight.BOLD,
                                                    color="#2C3E50",
                                                ),
                                            ],
                                            spacing=4,
                                        ),
                                    ],
                                    spacing=4,
                                ),
                                bgcolor="#FFF8EC",
                                border_radius=10,
                                padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                                expand=True,
                            ),
                            ft.Container(width=10),
                            # overdue chip
                            ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Row(
                                            [
                                                ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, size=14, color="#C62828"),
                                                ft.Text("Overdue", size=11, color="#C62828", weight=ft.FontWeight.W_600),
                                            ],
                                            spacing=4,
                                        ),
                                        ft.Text(
                                            f"DH{item['overdue_amount']:,.2f}",
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color="#C62828",
                                        ),
                                    ],
                                    spacing=4,
                                ),
                                bgcolor="#FFEBEE",
                                border_radius=10,
                                padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                                expand=True,
                            ),
                        ],
                    ),
                ],
                spacing=0,
            ),
            bgcolor="#FFFFFF",
            border_radius=14,
            padding=ft.Padding.symmetric(horizontal=16, vertical=16),
            border=ft.border.Border(
                left=ft.BorderSide(4, "#EF5350"),
            ),
            on_click=lambda e, i=item: open_edit_sheet(i),
            ink=True,
        )

    # ── directory card ─────────────────────────
    def directory_card(item: dict):
        status = item["status"]
        style  = STATUS_STYLE.get(status, STATUS_STYLE["inactive"])

        # bottom row varies per status
        def bottom_row():
            if status == "inactive":
                return ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.PHONE_OUTLINED, size=13, color="#F5A623"),
                                ft.Text(item["phone"], size=12, color="#F5A623"),
                            ],
                            spacing=4,
                        ),
                        ft.Text(
                            f"Last rental: {item['last_rental']}",
                            size=12,
                            color="#9E9E9E",
                        ),
                    ],
                    spacing=16,
                )
            elif status == "paid":
                return ft.Column(
                    [
                        ft.Divider(height=1, color="#F0F0F0"),
                        ft.Row(
                            [
                                ft.Text("Rentals", size=12, color="#9E9E9E"),
                                ft.Text(
                                    str(item["active_rentals"]),
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color="#F5A623",
                                ),
                                ft.Container(width=10),
                                ft.Text("Status", size=12, color="#9E9E9E"),
                                ft.Container(
                                    content=ft.Text(
                                        style["label"],
                                        size=12,
                                        weight=ft.FontWeight.W_600,
                                        color=style["color"],
                                    ),
                                    bgcolor=style["bg"],
                                    border_radius=20,
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                                ),
                            ],
                            spacing=8,
                        ),
                        ft.Container(height=4),
                        ft.Row(
                            [
                                ft.ElevatedButton(
                                    content=ft.Row(
                                        [
                                            ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, size=16, color="#2C3E50"),
                                            ft.Text("New Rental", size=13, weight=ft.FontWeight.W_600, color="#2C3E50"),
                                        ],
                                        spacing=6,
                                        alignment=ft.MainAxisAlignment.CENTER,
                                    ),
                                    style=ft.ButtonStyle(
                                        bgcolor="#F5A623",
                                        shape=ft.RoundedRectangleBorder(radius=10),
                                        padding=ft.Padding.symmetric(horizontal=20, vertical=14),
                                    ),
                                    expand=True,
                                    on_click=lambda e: page.go("/add-rental"),
                                ),
                                ft.Container(width=8),
                                ft.Container(
                                    content=ft.Icon(ft.Icons.PHONE_OUTLINED, size=18, color="#1565C0"),
                                    width=48,
                                    height=48,
                                    bgcolor="#E3F2FD",
                                    border_radius=10,
                                    alignment=ft.Alignment.CENTER,
                                    on_click=lambda e, p=item["phone"]: page.show_dialog(
                                        ft.SnackBar(ft.Text(f"📞 {p}"), bgcolor="#1565C0")
                                    ) if p else page.show_dialog(ft.SnackBar(ft.Text("No phone number"), bgcolor="#9E9E9E")),
                                ),
                            ],
                        ),
                    ],
                    spacing=10,
                )
            else:
                # good_standing
                return ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.PHONE_OUTLINED, size=13, color="#F5A623"),
                                ft.Text(item["phone"], size=12, color="#F5A623"),
                            ],
                            spacing=4,
                        ),
                        ft.Row(
                            [
                                ft.Container(
                                    width=7, height=7,
                                    bgcolor="#F5A623",
                                    border_radius=4,
                                ),
                                ft.Text(
                                    f"{item['active_rentals']} Active Rentals",
                                    size=12,
                                    color="#7F8C8D",
                                ),
                            ],
                            spacing=6,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )

        def open_more_options(e, i=item):
            def do_edit(ev):
                page.pop_dialog()
                open_edit_sheet(i)

            def do_delete(ev):
                page.pop_dialog()

                def confirm_delete(ev2):
                    page.pop_dialog()
                    try:
                        CustomerService.delete_customer(i["id"])
                        nonlocal customers_data
                        customers_data = _load_customers()
                        rebuild_list()
                        page.show_dialog(ft.SnackBar(ft.Text("Customer deleted."), bgcolor="#E53935"))
                    except Exception as ex:
                        page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

                def cancel_delete(ev2):
                    page.pop_dialog()

                dlg = ft.AlertDialog(
                    title=ft.Text("Delete Customer?"),
                    content=ft.Text(f"Delete \"{i['name']}\"? This cannot be undone."),
                    actions=[
                        ft.TextButton("Cancel", on_click=cancel_delete),
                        ft.TextButton("Delete", style=ft.ButtonStyle(color="#E53935"), on_click=confirm_delete),
                    ],
                )
                page.show_dialog(dlg)

            opts_bs = ft.BottomSheet(
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.EDIT_OUTLINED, color="#2C3E50"),
                                title=ft.Text("Edit Customer", color="#2C3E50"),
                                on_click=do_edit,
                            ),
                            ft.ListTile(
                                leading=ft.Icon(ft.Icons.DELETE_OUTLINE, color="#E53935"),
                                title=ft.Text("Delete Customer", color="#E53935"),
                                on_click=do_delete,
                            ),
                        ],
                        spacing=0,
                        tight=True,
                    ),
                    padding=ft.Padding.symmetric(vertical=8),
                ),
                open=True,
            )
            page.show_dialog(opts_bs)

        return ft.Container(
            content=ft.Column(
                [
                    # header row
                    ft.Row(
                        [
                            avatar(item, 52),
                            ft.Column(
                                [
                                    ft.Text(
                                        item["name"],
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Text(
                                        item["contact"],
                                        size=12,
                                        color="#7F8C8D",
                                    ),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            # badge or more-menu
                            ft.Container(
                                content=(
                                    ft.Container(
                                        content=ft.Text(
                                            style["label"],
                                            size=11,
                                            weight=ft.FontWeight.W_600,
                                            color=style["color"],
                                            text_align=ft.TextAlign.CENTER,
                                        ),
                                        bgcolor=style["bg"],
                                        border_radius=20,
                                        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                                    )
                                    if status == "good_standing"
                                    else ft.IconButton(
                                        icon=ft.Icons.MORE_VERT,
                                        icon_size=20,
                                        icon_color="#9E9E9E",
                                        on_click=lambda e, i=item: open_more_options(e, i),
                                    )
                                ),
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Container(height=10),
                    bottom_row(),
                ],
                spacing=0,
            ),
            bgcolor="#FFFFFF",
            border_radius=14,
            padding=ft.Padding.symmetric(horizontal=16, vertical=16),
            on_click=lambda e, i=item: open_edit_sheet(i),
            ink=True,
        )

    # ── rebuild list ───────────────────────────
    def rebuild_list():
        filt  = selected_filter
        query = search_query.lower()

        def matches(item):
            if query and query not in item["name"].lower() and query not in item.get("contact","").lower() and query not in item.get("phone",""):
                return False
            if filt == "Active Rentals":
                return item.get("active_rentals", 0) > 0
            if filt == "Outstanding Debt":
                return item.get("status") == "overdue"
            return True

        recently = [
            recently_active_card(i)
            for i in customers_data["recently_active"]
            if matches(i)
        ]

        directory = [
            directory_card(i)
            for i in customers_data["directory"]
            if matches(i)
        ]

        controls = []

        if recently:
            controls += [
                ft.Container(
                    content=ft.Text(
                        "RECENTLY ACTIVE",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color="#9E9E9E",
                    ),
                    margin=ft.Margin.only(bottom=10),
                ),
                *recently,
                ft.Container(height=10),
            ]

        if directory:
            controls += [
                ft.Container(
                    content=ft.Text(
                        "A-Z DIRECTORY",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color="#9E9E9E",
                    ),
                    margin=ft.Margin.only(bottom=10),
                ),
                *directory,
            ]

        list_container.controls = controls
        page.update()

    # ── filter chip ────────────────────────────
    filter_row = ft.Ref[ft.Row]()

    def filter_chip(label: str):
        nonlocal selected_filter
        is_active = selected_filter == label

        def on_click(e, lbl=label):
            nonlocal selected_filter
            selected_filter = lbl
            filter_row.current.controls = [filter_chip(f) for f in FILTERS]
            rebuild_list()

        return ft.Container(
            content=ft.Text(
                label,
                size=13,
                weight=ft.FontWeight.W_600,
                color="#FFFFFF" if is_active else "#4A4A4A",
            ),
            bgcolor="#2C3E50" if is_active else "#FFFFFF",
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=18, vertical=9),
            border=None if is_active else ft.border.all(1, "#E0E0E0"),
            on_click=on_click,
        )

    # ── search handler ─────────────────────────
    def on_search_change(e):
        nonlocal search_query
        search_query = e.control.value
        rebuild_list()

    # initial build
    rebuild_list()

    def add_customer(e):
        page.go("/add-customer")
    # ── app bar ────────────────────────────────
    app_bar = create_app_bar(
        title="Customers",
        show_nav=True,
        actions=[
            ft.Container(
                content=ft.Icon(ft.Icons.ADD, size=22, color="#FFFFFF"),
                width=44,
                height=44,
                bgcolor="#F5A623",
                border_radius=22,
                alignment=ft.Alignment.CENTER,
                margin=ft.Margin.only(right=16),
                on_click= add_customer,
            )
        ],
    )

    return ft.View(
        route="/customers",
        bgcolor="#F5F5F5",
        appbar=app_bar,
        bottom_appbar=create_bottom_nav_bar(page, 3),
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        # ── page title ──
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Customers",
                                        size=28,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Text(
                                        "Tap any card to edit or delete",
                                        size=13,
                                        color="#7F8C8D",
                                    ),
                                ],
                                spacing=2,
                            ),
                            padding=ft.Padding.only(top=8, bottom=16),
                        ),

                        # ── search bar ──
                        ft.Container(
                            content=ft.TextField(
                                hint_text="Search name, phone, or company...",
                                prefix_icon=ft.Icons.SEARCH,
                                suffix_icon=ft.Icons.TUNE,
                                border_radius=20,
                                bgcolor="#FFFFFF",
                                border_color="#E0E0E0",
                                focused_border_color="#F5A623",
                                height=48,
                                width=350,
                                text_size=14,
                                content_padding=ft.Padding.symmetric(
                                    horizontal=16, vertical=0
                                ),
                                on_change=on_search_change,
                            ),
                            margin=ft.Margin.only(bottom=16),
                        ),

                        # ── filter chips ──
                        ft.Container(
                            content=ft.Row(
                                ref=filter_row,
                                controls=[filter_chip(f) for f in FILTERS],
                                spacing=8,
                                scroll=ft.ScrollMode.HIDDEN,
                            ),
                            margin=ft.Margin.only(bottom=20),
                        ),

                        # ── dynamic list ──
                        list_container,
                    ],
                    spacing=0,
                    expand=True,
                ),
                padding=ft.Padding.symmetric(horizontal=16, vertical=8),
                expand=True,
            )
        ],
    )