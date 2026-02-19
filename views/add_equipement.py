import flet as ft
from views.components import create_app_bar
from db import EquipmentService, ActivityService
from session import SessionManager

CATEGORIES = [
    "Excavators",
    "Lifts & Aerial",
    "Dozers & Graders",
    "Trucks & Mixers",
    "Generators",
    "Compactors",
    "Cranes",
    "Other",
]

CONDITIONS = ["New", "Good", "Fair", "Poor"]


def AddEquipmentView(page: ft.Page):

    # ── state ──────────────────────────────────
    view_state = {
        "quantity": 1,
        "selected_condition": "New",
        "selected_category": "",
        "photo_path": ""
    }

    # ── refs to mutable widgets ────────────────
    quantity_text      = ft.Ref[ft.Text]()
    condition_row      = ft.Ref[ft.Row]()
    photo_container    = ft.Ref[ft.Container]()

    # ── input fields ───────────────────────────
    equipment_name = ft.TextField(
        hint_text="e.g. Caterpillar 320 Excavator",
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E0E0E0",
        focused_border_color="#F5A623",
        text_size=14,
        height=52,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
    )

    daily_rate = ft.TextField(
        hint_text="0.00",
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E0E0E0",
        focused_border_color="#F5A623",
        text_size=14,
        height=52,
        keyboard_type=ft.KeyboardType.NUMBER,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        expand=True,
    )

    deposit = ft.TextField(
        hint_text="0.00",
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E0E0E0",
        focused_border_color="#F5A623",
        text_size=14,
        height=52,
        keyboard_type=ft.KeyboardType.NUMBER,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        expand=True,
    )

    # ── category dropdown ──────────────────────
    category_dropdown = ft.Dropdown(
        hint_text="Select category",
        border_radius=12,
        bgcolor="#FFFFFF",
        border_color="#E0E0E0",
        focused_border_color="#F5A623",
        text_size=14,
        height=52,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        options=[ft.dropdown.Option(c) for c in CATEGORIES],
        on_text_change=lambda e: view_state.update({"selected_category": e.control.value}),
    )

    # ── quantity stepper ───────────────────────
    def decrement(e):
        if view_state["quantity"] > 1:
            view_state["quantity"] -= 1
            quantity_text.current.value = str(view_state["quantity"])
            page.update()

    def increment(e):
        view_state["quantity"] += 1
        quantity_text.current.value = str(view_state["quantity"])
        page.update()

    quantity_stepper = ft.Container(
        content=ft.Row(
            [
                # minus
                ft.Container(
                    content=ft.Text("−", size=22, color="#4A4A4A", weight=ft.FontWeight.W_300),
                    width=52,
                    height=52,
                    alignment=ft.Alignment.CENTER,
                    on_click=decrement,
                ),
                # count
                ft.Container(
                    content=ft.Text(
                        ref=quantity_text,
                        value="1",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color="#2C3E50",
                    ),
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                ),
                # plus
                ft.Container(
                    content=ft.Container(
                        content=ft.Text("+", size=22, color="#F5A623", weight=ft.FontWeight.W_500),
                        width=44,
                        height=44,
                        bgcolor="#FFF3CC",
                        border_radius=10,
                        alignment=ft.Alignment.CENTER,
                    ),
                    width=60,
                    height=52,
                    alignment=ft.Alignment.CENTER,
                    on_click=increment,
                ),
            ],
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor="#FFFFFF",
        border_radius=12,
        border=ft.border.all(1, "#E0E0E0"),
        height=52,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )

    # ── condition selector ─────────────────────
    def condition_chip(label: str):
        is_active = view_state["selected_condition"] == label

        def on_click(e, lbl=label):
            view_state["selected_condition"] = lbl
            condition_row.current.controls = [condition_chip(c) for c in CONDITIONS]
            page.update()

        return ft.Container(
            content=ft.Text(
                label,
                size=13,
                weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.W_400,
                color="#2C3E50" if is_active else "#9E9E9E",
            ),
            border=ft.border.all(2 if is_active else 1, "#2C3E50" if is_active else "#E0E0E0"),
            border_radius=10,
            padding=ft.Padding.symmetric(horizontal=18, vertical=10),
            bgcolor="#FFFFFF",
            on_click=on_click,
        )

    # ── photo picker ──────────────────────────
    file_picker = ft.FilePicker()

    async def on_photo_tap(e):
        result = await file_picker.pick_files(
            dialog_title="Select Equipment Photo",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=False,
        )
        if result and len(result) > 0:
            file_path = result[0].path
            if file_path:
                view_state["photo_path"] = file_path
                # update photo area to show preview
                photo_container.current.content = ft.Column(
                    [
                        ft.Container(
                            content=ft.Image(
                                src=file_path,
                                fit=ft.BoxFit.COVER,
                                border_radius=ft.border_radius.all(12),
                            ),
                            width=140,
                            height=120,
                            border_radius=12,
                            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        ),
                        ft.Container(height=8),
                        ft.Text("Tap to change photo", size=13, color="#9E9E9E"),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                )
                page.update()
 
    photo_area = ft.Container(
        ref=photo_container,
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Stack(
                        [
                            ft.Container(
                                content=ft.Icon(ft.Icons.CAMERA_ALT_OUTLINED, size=38, color="#BDBDBD"),
                                width=68,
                                height=68,
                                bgcolor="#EEEEEE",
                                border_radius=34,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Container(
                                content=ft.Icon(ft.Icons.ADD, size=14, color="#FFFFFF"),
                                width=22,
                                height=22,
                                bgcolor="#9E9E9E",
                                border_radius=11,
                                alignment=ft.Alignment.CENTER,
                                right=0,
                                top=0,
                            ),
                        ],
                    ),
                    height=68,
                    width=68,
                ),
                ft.Container(height=10),
                ft.Text("Tap to add photo", size=14, color="#9E9E9E"),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        height=190,
        border_radius=16,
        border=ft.border.all(2, "#CCCCCC"),
        # dashed border workaround via bgcolor
        bgcolor="#F9F9F9",
        alignment=ft.Alignment.CENTER,
        on_click=on_photo_tap,
    )

    # ── section label ──────────────────────────
    def section_label(text: str):
        return ft.Container(
            content=ft.Text(
                text,
                size=11,
                weight=ft.FontWeight.W_700,
                color="#9E9E9E",
            ),
            margin=ft.Margin.only(top=20, bottom=12),
        )

    def field_label(text: str):
        return ft.Container(
            content=ft.Text(
                text,
                size=14,
                weight=ft.FontWeight.W_500,
                color="#2C3E50",
            ),
            margin=ft.Margin.only(bottom=8),
        )

    # ── validation & save ──────────────────────
    def on_save(e):
        errors = []
        if not equipment_name.value:
            equipment_name.error_text = "Required"
            errors.append("name")
        else:
            equipment_name.error_text = ""

        if not view_state["selected_category"]:
            errors.append("category")

        if errors:
            page.update()
            return

        try:
            EquipmentService.create_equipment(
                owner_uid=SessionManager.get_user_id(),
                name=equipment_name.value,
                category=view_state["selected_category"],
                price_per_day=float(daily_rate.value or 0),
                units=view_state["quantity"],
                condition=view_state["selected_condition"],
                status="Available",
            )
            ActivityService.create_activity(
                activity_type="maintenance",
                title="New Equipment",
                subtitle=f"{equipment_name.value} • {view_state['selected_category']}",
                owner_uid=SessionManager.get_user_id(),
                status="Available",
            )
            snack_bar = ft.SnackBar(
                ft.Text("Equipment saved successfully!", color="#FFFFFF"),
                bgcolor="#4CAF50",
            )
            page.show_dialog(snack_bar)
            page.update()
            page.go("/inventory")
        except Exception as ex:
            snack_bar = ft.SnackBar(
                ft.Text(f"Error: {ex}", color="#FFFFFF"),
                bgcolor="#E53935",
            )
            page.show_dialog(snack_bar)
            page.update()

    def on_cancel(e):
        page.go("/inventory")

    # ── app bar ────────────────────────────────
    app_bar = create_app_bar(
        title="New Equipment",
        show_nav=False,
        actions=[
            ft.TextButton(
                "Save",
                style=ft.ButtonStyle(color="#F5A623"),
                on_click=on_save,
            )
        ],
    )
    # override leading with Cancel text
    app_bar.leading = ft.TextButton(
        "Cancel",
        style=ft.ButtonStyle(color="#9E9E9E"),
        on_click=on_cancel,
    )
    app_bar.leading_width = 80

    # ── view ───────────────────────────────────
    return ft.View(
        route="/add-equipment",
        scroll=ft.ScrollMode.HIDDEN,
        bgcolor="#F5F5F5",
        appbar=app_bar,
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Container(height=8),

                        # ── photo upload ──
                        photo_area,

                        # ══ DETAILS ══════════════════════════
                        section_label("DETAILS"),

                        field_label("Equipment Name"),
                        equipment_name,

                        ft.Container(height=14),

                        field_label("Category"),
                        category_dropdown,

                        # ══ PRICING & INVENTORY ═══════════════
                        section_label("PRICING & INVENTORY"),

                        # daily rate + deposit side-by-side
                        ft.Row(
                            [
                                ft.Column(
                                    [
                                        field_label("Daily Rate"),
                                        daily_rate,
                                    ],
                                    spacing=0,
                                    expand=True,
                                ),
                                ft.Container(width=12),
                                ft.Column(
                                    [
                                        field_label("Deposit"),
                                        deposit,
                                    ],
                                    spacing=0,
                                    expand=True,
                                ),
                            ],
                        ),

                        ft.Container(height=14),

                        field_label("Quantity Available"),
                        quantity_stepper,

                        ft.Container(height=14),

                        field_label("Condition"),
                        ft.Row(
                            ref=condition_row,
                            controls=[condition_chip(c) for c in CONDITIONS],
                            spacing=8,
                        ),

                        # ── save button ──
                        ft.Container(height=28),
                        ft.ElevatedButton(
                            content=ft.Row(
                                [
                                    ft.Icon(ft.Icons.SAVE_ALT_OUTLINED, size=18, color="#2C3E50"),
                                    ft.Text(
                                        "Save Equipment",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color="#2C3E50",
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=10,
                            ),
                            style=ft.ButtonStyle(
                                bgcolor="#F5A623",
                                shape=ft.RoundedRectangleBorder(radius=14),
                                padding=ft.Padding.symmetric(vertical=16),
                            ),
                            width=float("inf"),
                            on_click=on_save,
                        ),

                        ft.Container(height=30),
                    ],
                    spacing=0,
                ),
                padding=ft.Padding.symmetric(horizontal=20, vertical=8),
            )
        ],
    )