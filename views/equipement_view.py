import flet as ft
from views.components import create_app_bar
from views.dashboard_view import create_bottom_nav_bar 
from db import EquipmentService
from session import SessionManager

# ─────────────────────────────────────────────
#  Load equipment from Firestore
# ─────────────────────────────────────────────
def _load_equipment():
    """Fetch equipment from Firestore and map to card-friendly dicts."""
    raw = EquipmentService.get_equipment_by_owner(SessionManager.get_user_id())
    items = []
    for eq in raw:
        status = eq.get("status", "Available")
        units = eq.get("units", 0)
        if status == "Service":
            extra_icon = ft.Icons.BUILD_OUTLINED
            extra_text = "In Shop"
        else:
            extra_icon = ft.Icons.INVENTORY_2_OUTLINED
            extra_text = f"{units} unit{'s' if units != 1 else ''}"
        items.append({
            "id": eq.get("id", ""),
            "name": eq.get("name", ""),
            "subtitle": eq.get("subtitle", eq.get("category", "")),
            "category": eq.get("category", ""),
            "status": status,
            "price_per_day": eq.get("price_per_day", 0),
            "units": units,
            "condition": eq.get("condition", "Good"),
            "units_label": extra_text,
            "image": eq.get("image", ""),
            "extra_icon": extra_icon,
            "extra_text": extra_text,
        })
    return items


# ─────────────────────────────────────────────
#  Status helpers
# ─────────────────────────────────────────────
STATUS_STYLE = {
    "Available": {"bg": "#E8F5E9", "color": "#388E3C"},
    "Rented":    {"bg": "#E3F2FD", "color": "#1565C0"},
    "Service":   {"bg": "#FFF3E0", "color": "#E65100"},
}

FILTERS = ["All", "Available", "Rented", "Maintenance"]

CATEGORIES = [
    "Excavators", "Lifts & Aerial", "Dozers & Graders",
    "Trucks & Mixers", "Generators", "Compactors", "Cranes", "Other",
]
CONDITIONS = ["New", "Good", "Fair", "Poor"]
STATUSES   = ["Available", "Rented", "Service"]


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
def EquipmentView(page: ft.Page):

    # ── state ──────────────────────────────────
    view_state = {
        "filter": "All",
        "search": "",
        "items": _load_equipment(),
    }

    # container that holds the equipment list – we re-build it on filter/search
    list_container = ft.Column(spacing=10, scroll=ft.ScrollMode.HIDDEN, expand=True)

    # ── status badge ───────────────────────────
    def status_badge(status: str):
        style = STATUS_STYLE.get(status, {"bg": "#F5F5F5", "color": "#757575"})
        return ft.Container(
            content=ft.Text(
                status,
                size=11,
                weight=ft.FontWeight.W_600,
                color=style["color"],
            ),
            bgcolor=style["bg"],
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        )

    # ── edit bottom sheet ──────────────────────
    def open_edit_sheet(item: dict):
        # local edit state
        edit_state = {
            "name": item["name"],
            "category": item["category"] or item["subtitle"],
            "price": str(item["price_per_day"]),
            "units": item["units"],
            "condition": item["condition"],
            "status": item["status"],
        }

        name_field = ft.TextField(
            value=edit_state["name"],
            label="Equipment Name",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        price_field = ft.TextField(
            value=edit_state["price"],
            label="Daily Rate",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            keyboard_type=ft.KeyboardType.NUMBER,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        )
        units_text = ft.Ref[ft.Text]()
        units_val  = {"v": edit_state["units"]}

        def dec_units(e):
            if units_val["v"] > 1:
                units_val["v"] -= 1
                units_text.current.value = str(units_val["v"])
                page.update()

        def inc_units(e):
            units_val["v"] += 1
            units_text.current.value = str(units_val["v"])
            page.update()

        units_stepper = ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Text("−", size=20, color="#4A4A4A"),
                    width=44, height=44,
                    alignment=ft.Alignment.CENTER,
                    on_click=dec_units,
                ),
                ft.Container(
                    content=ft.Text(ref=units_text, value=str(units_val["v"]),
                                    size=16, weight=ft.FontWeight.BOLD, color="#2C3E50"),
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Container(
                    content=ft.Container(
                        content=ft.Text("+", size=20, color="#F5A623"),
                        width=38, height=38,
                        bgcolor="#FFF3CC",
                        border_radius=8,
                        alignment=ft.Alignment.CENTER,
                    ),
                    width=52, height=44,
                    alignment=ft.Alignment.CENTER,
                    on_click=inc_units,
                ),
            ], spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor="#FFFFFF",
            border_radius=10,
            border=ft.border.all(1, "#E0E0E0"),
            height=48,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )

        # category dropdown
        cat_ref = ft.Ref[ft.Dropdown]()
        category_dd = ft.Dropdown(
            ref=cat_ref,
            value=edit_state["category"] if edit_state["category"] in CATEGORIES else None,
            label="Category",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
            options=[ft.dropdown.Option(c) for c in CATEGORIES],
        )

        # condition chips
        cond_row_ref = ft.Ref[ft.Row]()
        cond_state   = {"v": edit_state["condition"]}

        def cond_chip(label):
            active = cond_state["v"] == label
            def on_click(e, lbl=label):
                cond_state["v"] = lbl
                cond_row_ref.current.controls = [cond_chip(c) for c in CONDITIONS]
                page.update()
            return ft.Container(
                content=ft.Text(label, size=12,
                                weight=ft.FontWeight.W_600 if active else ft.FontWeight.W_400,
                                color="#2C3E50" if active else "#9E9E9E"),
                border=ft.border.all(2 if active else 1, "#2C3E50" if active else "#E0E0E0"),
                border_radius=8,
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                bgcolor="#FFFFFF",
                on_click=on_click,
            )

        # status dropdown
        status_dd = ft.Dropdown(
            value=edit_state["status"],
            label="Status",
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#E0E0E0",
            focused_border_color="#F5A623",
            text_size=14,
            height=52,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
            options=[ft.dropdown.Option(s) for s in STATUSES],
        )

        def on_save_edit(e):
            if not name_field.value:
                name_field.error_text = "Required"
                page.update()
                return
            try:
                EquipmentService.update_equipment(
                    item["id"],
                    name=name_field.value,
                    category=cat_ref.current.value or edit_state["category"],
                    price_per_day=float(price_field.value or 0),
                    units=units_val["v"],
                    condition=cond_state["v"],
                    status=status_dd.value or edit_state["status"],
                )
                # update local state
                view_state["items"] = _load_equipment()
                rebuild_list()
                page.pop_dialog()
                page.show_dialog(ft.SnackBar(ft.Text("Equipment updated!"), bgcolor="#4CAF50"))
            except Exception as ex:
                page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

        def on_delete(e):
            def confirm_delete(e):
                page.pop_dialog()
                try:
                    EquipmentService.delete_equipment(item["id"])
                    view_state["items"] = [i for i in view_state["items"] if i["id"] != item["id"]]
                    rebuild_list()
                    page.pop_dialog()
                    page.show_dialog(ft.SnackBar(ft.Text("Equipment deleted."), bgcolor="#E53935"))
                except Exception as ex:
                    page.show_dialog(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="#E53935"))

            def cancel_delete(e):
                page.pop_dialog()

            dlg = ft.AlertDialog(
                title=ft.Text("Delete Equipment?"),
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
                            ft.Text("Edit Equipment", size=18, weight=ft.FontWeight.BOLD, color="#2C3E50"),
                            ft.IconButton(icon=ft.Icons.CLOSE, icon_color="#9E9E9E",
                                          on_click=lambda e: page.pop_dialog()),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Divider(height=1, color="#F0F0F0"),
                        ft.Container(height=8),
                        name_field,
                        ft.Container(height=10),
                        category_dd,
                        ft.Container(height=10),
                        ft.Row([
                            ft.Column([ft.Text("Daily Rate", size=13, color="#7F8C8D"), price_field],
                                      spacing=4, expand=True),
                            ft.Container(width=10),
                            ft.Column([ft.Text("Status", size=13, color="#7F8C8D"), status_dd],
                                      spacing=4, expand=True),
                        ]),
                        ft.Container(height=10),
                        ft.Text("Quantity", size=13, color="#7F8C8D"),
                        units_stepper,
                        ft.Container(height=10),
                        ft.Text("Condition", size=13, color="#7F8C8D"),
                        ft.Row(ref=cond_row_ref, controls=[cond_chip(c) for c in CONDITIONS], spacing=6),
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
                                    ft.Text("Save Changes", size=14, color="#2C3E50", weight=ft.FontWeight.BOLD),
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

    # ── equipment card ─────────────────────────
    def equipment_card(item: dict):
        is_service = item["status"] == "Service"
        price_color = "#9E9E9E" if is_service else "#F5A623"

        return ft.Container(
            content=ft.Row(
                [
                    # ── thumbnail ──
                    ft.Container(
                        content=ft.Image(
                            src=item["image"],
                            width=100,
                            height=100,
                            fit=ft.BoxFit.COVER,
                            border_radius=ft.BorderRadius(12, 12, 12, 12),
                            error_content=ft.Container(
                                content=ft.Icon(
                                    ft.Icons.CONSTRUCTION,
                                    size=36,
                                    color="#BDBDBD",
                                ),
                                bgcolor="#F5F5F5",
                                border_radius=12,
                                width=100,
                                height=100,
                                alignment=ft.Alignment.CENTER,
                            ),
                        ),
                        width=100,
                        height=100,
                        border_radius=12,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    ),

                    # ── info ──
                    ft.Container(
                        content=ft.Column(
                            [
                                # name + badge
                                ft.Row(
                                    [
                                        ft.Text(
                                            item["name"],
                                            size=14,
                                            weight=ft.FontWeight.BOLD,
                                            color="#2C3E50",
                                            expand=True,
                                        ),
                                        status_badge(item["status"]),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                # subtitle
                                ft.Text(
                                    item["subtitle"],
                                    size=12,
                                    color="#7F8C8D",
                                ),
                                ft.Container(height=6),
                                # units row + price col
                                ft.Row(
                                    [
                                        # units icon + text
                                        ft.Row(
                                            [
                                                ft.Icon(
                                                    item["extra_icon"],
                                                    size=14,
                                                    color="#7F8C8D",
                                                ),
                                                ft.Text(
                                                    item["extra_text"],
                                                    size=12,
                                                    color="#7F8C8D",
                                                ),
                                            ],
                                            spacing=4,
                                        ),
                                        # price
                                        ft.Column(
                                            [
                                                ft.Text(
                                                    f"DH{item['price_per_day']:,}",
                                                    size=22,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=price_color,
                                                ),
                                                ft.Text(
                                                    "PER DAY",
                                                    size=10,
                                                    color="#9E9E9E",
                                                    weight=ft.FontWeight.W_500,
                                                ),
                                            ],
                                            spacing=0,
                                            horizontal_alignment=ft.CrossAxisAlignment.END,
                                        ),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    vertical_alignment=ft.CrossAxisAlignment.END,
                                ),
                            ],
                            spacing=4,
                        ),
                        expand=True,
                        padding=ft.Padding.only(left=12),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor="#FFFFFF",
            border_radius=16,
            padding=ft.Padding.symmetric(horizontal=14, vertical=14),
            on_click=lambda e, i=item: open_edit_sheet(i),
            ink=True,
        )

    # ── rebuild list ───────────────────────────
    def rebuild_list():
        filt  = view_state["filter"]
        query = view_state["search"].lower()

        filtered = [
            item for item in view_state["items"]
            if (filt == "All" or item["status"] == filt)
            and (query == "" or query in item["name"].lower() or query in item.get("subtitle", "").lower())
        ]

        list_container.controls = [equipment_card(item) for item in filtered]
        page.update()

    # ── filter chip ────────────────────────────
    def filter_chip(label: str):
        is_active = view_state["filter"] == label

        def on_click(e, lbl=label):
            view_state["filter"] = lbl
            # rebuild all chips
            filter_row.controls = [filter_chip(f) for f in FILTERS]
            rebuild_list()

        return ft.Container(
            content=ft.Text(
                label,
                size=13,
                weight=ft.FontWeight.W_600,
                color="#FFFFFF" if is_active else "#4A4A4A",
            ),
            bgcolor="#F5A623" if is_active else "#FFFFFF",
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=18, vertical=9),
            border=None if is_active else ft.border.all(1, "#E0E0E0"),
            on_click=on_click,
        )

    # ── search handler ─────────────────────────
    def on_search_change(e):
        view_state["search"] = e.control.value
        rebuild_list()

    # ── filter row (mutable) ───────────────────
    filter_row = ft.Row(
        [filter_chip(f) for f in FILTERS],
        spacing=8,
        scroll=ft.ScrollMode.HIDDEN,
    )

    # initial list build
    rebuild_list()
    def on_add_click(e):
        page.go("/add-equipment")
    # ── app bar ────────────────────────────────
    app_bar = create_app_bar(
        title="Inventory",          # title is custom (left-aligned), not centred
        show_nav=True,
        actions=[
            ft.Container(
                content=ft.Icon(ft.Icons.ADD, size=22, color="#2C3E50"),
                width=44,
                height=44,
                bgcolor="#F5A623",
                border_radius=22,
                alignment=ft.Alignment.CENTER,
                margin=ft.Margin.only(right=16),
                on_click=on_add_click,
            )
        ],
    )

    # ─────────────────────────────────────────
    return ft.View(
        route="/inventory",
        bgcolor="#F5F5F5",
        appbar=app_bar,
        
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        # ── page title ──
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Inventory",
                                        size=28,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                    ft.Text(
                                        "Tap any item to edit or delete",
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
                                hint_text="Search excavator, lift...",
                                prefix_icon=ft.Icons.SEARCH,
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
                            margin=ft.Margin.only(bottom=20),
                        ),

                        # ── filter chips ──
                        ft.Container(
                            content=filter_row,
                            margin=ft.Margin.only(bottom=20),
                        ),

                        # ── equipment list ──
                        list_container,
                    ],
                    spacing=0,
                    expand=True,
                ),
                padding=ft.Padding.symmetric(horizontal=16, vertical=8),
                expand=True,
            )
        ],
        bottom_appbar=create_bottom_nav_bar(page, 1), 

    )