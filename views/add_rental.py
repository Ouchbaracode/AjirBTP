import flet as ft
import datetime
from db import CustomerService, EquipmentService, RentalService, ActivityService
from session import SessionManager
import uuid

# ─── Design Tokens ────────────────────────────────────────────────────────────
GOLD        = "#F5A623"
GOLD_DARK   = "#E09410"
BLACK       = "#1A1A1A"
WHITE       = "#FFFFFF"
BG          = "#F5F3EE"
CARD_BG     = "#FFFFFF"
BORDER      = "#E0E0E0"
LABEL_CLR   = "#888888"
SECTION_CLR = "#444444"

# ─── Load live data ───────────────────────────────────────────────────────────────
def _load_dropdown_data():
    raw_customers = CustomerService.get_customers_by_owner(SessionManager.get_user_id())
    customers = [
        {"key": c.get("id", ""), "name": c.get("company_name") or c.get("full_name", ""), "tag": c.get("status", "")}
        for c in raw_customers
    ]
    raw_equipment = EquipmentService.get_equipment_by_owner(SessionManager.get_user_id())
    equipment = [
        {"key": e.get("id", ""), "name": e.get("name", ""), "status": e.get("status", "Available"),
         "price_per_day": e.get("price_per_day", 0)}
        for e in raw_equipment
    ]
    return customers, equipment

DEFAULT_DAILY_RATE = 350.0
DEPOSIT    = 500.0


# ══════════════════════════════════════════════════════════════════════════════
#  ADD RENTAL VIEW
# ══════════════════════════════════════════════════════════════════════════════

def AddRentalView(page: ft.Page) -> ft.View:

    # ── Load live data ─────────────────────────────────────────────────────────
    available_customers, available_equipment = _load_dropdown_data()
    DAILY_RATE = available_equipment[0]["price_per_day"] if available_equipment else DEFAULT_DAILY_RATE

    # ── State ─────────────────────────────────────────────────────────────────
    selected_equipment: list[dict] = []

    # ── Refs ──────────────────────────────────────────────────────────────────
    equip_dropdown_ref = ft.Ref[ft.Dropdown]()
    equip_chips_ref    = ft.Ref[ft.Column]()
    total_text_ref     = ft.Ref[ft.Text]()
    duration_text_ref  = ft.Ref[ft.Text]()
    start_date_ref     = ft.Ref[ft.Text]()
    end_date_ref       = ft.Ref[ft.Text]()

    # ── Helpers ───────────────────────────────────────────────────────────────
    def section_header(title: str) -> ft.Row:
        return ft.Row(
            controls=[
                ft.Container(
                    width=4, height=20,
                    bgcolor=GOLD,
                    border_radius=ft.border_radius.all(2),
                ),
                ft.Text(
                    title,
                    size=13,
                    weight=ft.FontWeight.W_700,
                    color=SECTION_CLR,
                ),
            ],
            spacing=10,
        )

    def card(content: ft.Control) -> ft.Container:
        return ft.Container(
            content=content,
            bgcolor=CARD_BG,
            border_radius=ft.border_radius.all(12),
            border=ft.border.all(1, BORDER),
            padding=ft.padding.symmetric(horizontal=16, vertical=14),
        )

    def field_label(text: str) -> ft.Text:
        return ft.Text(text, size=13, color=LABEL_CLR, weight=ft.FontWeight.W_500)

    def divider() -> ft.Divider:
        return ft.Divider(height=1, color="#F0F0F0")

    # ── Recalculate totals ────────────────────────────────────────────────────
    def recalculate(*_):
        try:
            from datetime import datetime
            d1   = datetime.strptime(start_date_ref.current.value, "%m/%d/%Y")
            d2   = datetime.strptime(end_date_ref.current.value,   "%m/%d/%Y")
            days = max((d2 - d1).days, 1)
        except Exception:
            days = 5

        total = DAILY_RATE * days * max(len(selected_equipment), 1)

        if duration_text_ref.current:
            duration_text_ref.current.value = f"{days} Day{'s' if days != 1 else ''}"
            duration_text_ref.current.update()
        if total_text_ref.current:
            total_text_ref.current.value = f"${total:,.2f}"
            total_text_ref.current.update()

    # ── Equipment multi-select ────────────────────────────────────────────────
    def on_equipment_select(e):
        if not e.control.value:
            return
        eq_id  = e.control.value
        eq_obj = next((x for x in available_equipment if x["key"] == eq_id), None)
        if eq_obj and eq_id not in [x["id"] for x in selected_equipment]:
            selected_equipment.append(
                {"id": eq_id, "name": eq_obj["name"], "status": eq_obj["status"]}
            )
            update_equipment_chips()
        e.control.value = None
        e.control.update()

    def remove_equipment(eq_id: str):
        nonlocal selected_equipment
        selected_equipment = [x for x in selected_equipment if x["id"] != eq_id]
        update_equipment_chips()
        recalculate()

    def update_equipment_chips():
        chips_col = equip_chips_ref.current
        if chips_col is None:
            return
        chips_col.controls.clear()
        for eq in selected_equipment:
            available = eq["status"] == "Available"
            dot_color = "#4CAF50" if available else "#FF9800"
            chips_col.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                width=8, height=8,
                                bgcolor=dot_color,
                                border_radius=ft.border_radius.all(4),
                                margin=ft.margin.only(right=4),
                            ),
                            ft.Text(
                                eq["name"],
                                size=13,
                                color=BLACK,
                                weight=ft.FontWeight.W_500,
                                expand=True,
                            ),
                            ft.Text(
                                eq["status"],
                                size=11,
                                color=dot_color,
                                weight=ft.FontWeight.W_500,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CLOSE,
                                icon_size=16,
                                icon_color="#AAAAAA",
                                padding=ft.padding.only(left=4),
                                tooltip="Remove",
                                on_click=lambda _, eid=eq["id"]: remove_equipment(eid),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                    ),
                    bgcolor="#F9F9F9",
                    border_radius=ft.border_radius.all(8),
                    border=ft.border.all(1, BORDER),
                    padding=ft.padding.symmetric(horizontal=12, vertical=8),
                )
            )
        chips_col.update()
        recalculate()

    # ── Equipment section ─────────────────────────────────────────────────────
    equip_dropdown = ft.Dropdown(
        ref=equip_dropdown_ref,
        label="Select Equipment",
        hint_text="Choose equipment for this rental",
        options=[
            ft.dropdown.Option(eq["key"], f"{eq['name']}  ·  {eq['status']}")
            for eq in available_equipment
        ],
        border_radius=8,
        bgcolor=WHITE,
        border_color=BORDER,
        focused_border_color=GOLD,
        label_style=ft.TextStyle(color=LABEL_CLR),
        text_style=ft.TextStyle(color=BLACK),
        on_text_change=on_equipment_select,
    )

    equip_chips_col = ft.Column(ref=equip_chips_ref, controls=[], spacing=6)

    equipment_section = ft.Container(
        content=ft.Column(
            controls=[
                equip_dropdown,
                ft.Container(height=4),
                equip_chips_col,
            ],
            spacing=4,
        ),
        padding=ft.padding.all(0),
    )

    # ── Customer dropdown ─────────────────────────────────────────────────────
    customer_dropdown = ft.Dropdown(
        label="Select Customer",
        hint_text="Choose a customer",
        value=available_customers[0]["key"] if available_customers else None,
        options=[
            ft.dropdown.Option(c["key"], f"{c['name']}  ·  {c['tag']}")
            for c in available_customers
        ],
        border_radius=8,
        bgcolor=WHITE,
        border_color=BORDER,
        focused_border_color=GOLD,
        label_style=ft.TextStyle(color=LABEL_CLR),
        text_style=ft.TextStyle(color=BLACK),
    )

    # ── Date Pickers ──────────────────────────────────────────────────────────
    def on_date_change(e):
        if e.control == start_picker:
            start_date_ref.current.value = e.control.value.strftime("%m/%d/%Y")
        elif e.control == end_picker:
            end_date_ref.current.value = e.control.value.strftime("%m/%d/%Y")
        
        start_date_ref.current.update()
        end_date_ref.current.update()
        recalculate()

    start_picker = ft.DatePicker(
        on_change=on_date_change,
    )
    end_picker = ft.DatePicker(
        on_change=on_date_change,
    )
    
    # Using page.show_dialog as per user logic
    
    # ── Date field ────────────────────────────────────────────────────────────
    def date_field(label: str, initial: str, ref: ft.Ref, picker: ft.DatePicker) -> ft.Container:
        return ft.Container(
            expand=True,
            content=ft.Column(
                controls=[
                    field_label(label),
                    ft.Container( # Use Container for click target
                        content=card(
                            ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.CALENDAR_MONTH_OUTLINED, color=GOLD, size=18),
                                    ft.Text(
                                        initial,
                                        ref=ref,
                                        size=14,
                                        color=BLACK,
                                        weight=ft.FontWeight.W_500,
                                    ),
                                ],
                                spacing=10,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            )
                        ),
                        on_click=lambda _: page.show_dialog(picker),
                    ),
                ],
                spacing=6,
            ),
        )

    # ── Deposit field ─────────────────────────────────────────────────────────
    deposit_field = ft.TextField(
        value="500",
        prefix_icon=ft.Icons.ATTACH_MONEY,
        border_radius=10,
        bgcolor=WHITE,
        border_color=BORDER,
        focused_border_color=GOLD,
        text_style=ft.TextStyle(color=BLACK, size=14),
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    # ── Summary card ──────────────────────────────────────────────────────────
    summary_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Daily Rate",  size=13, color=LABEL_CLR),
                        ft.Text(f"${DAILY_RATE:,.2f}", size=13, color=BLACK, weight=ft.FontWeight.W_600),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                divider(),
                ft.Row(
                    controls=[
                        ft.Text("Duration", size=13, color=LABEL_CLR),
                        ft.Text(
                            "5 Days",
                            ref=duration_text_ref,
                            size=13, color=BLACK,
                            weight=ft.FontWeight.W_600,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                divider(),
                ft.Row(
                    controls=[
                        ft.Text("Equipment Selected", size=13, color=LABEL_CLR),
                        ft.Text("0", size=13, color=BLACK, weight=ft.FontWeight.W_600),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Container(height=8),
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text("Total Estimate", size=14, color=BLACK, weight=ft.FontWeight.W_700),
                                ft.Text("+ Deposit",      size=11, color=GOLD,  weight=ft.FontWeight.W_600),
                            ],
                            spacing=2,
                        ),
                        ft.Text(
                            f"${DAILY_RATE * 5:,.2f}",
                            ref=total_text_ref,
                            size=22,
                            color=BLACK,
                            weight=ft.FontWeight.W_800,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=10,
        ),
        bgcolor="#FAFAF8",
        border_radius=ft.border_radius.all(14),
        border=ft.border.all(1, BORDER),
        padding=ft.padding.symmetric(horizontal=18, vertical=16),
    )

    # ── Confirm rental ────────────────────────────────────────────────────────
    def on_confirm_rental(_):
        from datetime import datetime as dt
        cust_key = customer_dropdown.value
        cust_obj = next((c for c in available_customers if c["key"] == cust_key), {})

        try:
            d1 = dt.strptime(start_date_ref.current.value, "%m/%d/%Y")
            d2 = dt.strptime(end_date_ref.current.value,   "%m/%d/%Y")
            days = max((d2 - d1).days, 1)
        except Exception:
            d1 = dt.now()
            d2 = dt.now()
            days = 1

        total = DAILY_RATE * days * max(len(selected_equipment), 1)
        dep   = float(deposit_field.value or 0)

        try:
            RentalService.create_rental(
                rental_id=f"RNT-{uuid.uuid4().hex[:6].upper()}",
                customer_id=cust_key or "",
                customer_name=cust_obj.get("name", ""),
                equipment_ids=[e["id"] for e in selected_equipment],
                equipment_names=[e["name"] for e in selected_equipment],
                start_date=d1,
                end_date=d2,
                days=days,
                daily_rate=DAILY_RATE,
                total=total,
                deposit=dep,
                owner_uid=SessionManager.get_user_id(),
                status="Active",
                section="in_progress",
            )
            ActivityService.create_activity(
                activity_type="rental",
                title=f"New Rental: {cust_obj.get('name', 'Customer')}",
                subtitle=f"{len(selected_equipment)} item(s) • Total: ${total:,.2f}",
                owner_uid=SessionManager.get_user_id(),
                status="Active",
            )
            snack = ft.SnackBar(
                ft.Text("Rental created!", color="#FFFFFF"),
                bgcolor="#4CAF50",
            )
            page.show_dialog(snack)
            page.update()
            page.go("/rentals")
        except Exception as ex:
            snack = ft.SnackBar(
                ft.Text(f"Error: {ex}", color="#FFFFFF"),
                bgcolor="#E53935",
            )
            page.show_dialog(snack)
            page.update()

    # ── Confirm button ────────────────────────────────────────────────────────
    confirm_btn = ft.Container(
        content=ft.Row(
            controls=[
                ft.Text("Confirm Rental", size=16, color=BLACK, weight=ft.FontWeight.W_700),
                ft.Icon(ft.Icons.ARROW_FORWARD, color=BLACK, size=20),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        bgcolor=GOLD,
        border_radius=ft.border_radius.all(16),
        padding=ft.padding.symmetric(horizontal=24, vertical=18),
        ink=True,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=16,
            color=ft.Colors.with_opacity(0.35, GOLD),
            offset=ft.Offset(0, 6),
        ),
        on_click=on_confirm_rental,
    )

    # ── AppBar ────────────────────────────────────────────────────────────────
    app_bar = ft.AppBar(
        leading=ft.TextButton(
            "Cancel",
            style=ft.ButtonStyle(color=GOLD),
            on_click=lambda _: page.go("/dashboard"),
        ),
        leading_width=80,
        title=ft.Text(
            "New Rental",
            size=17,
            color=BLACK,
            weight=ft.FontWeight.W_700,
        ),
        center_title=True,
        bgcolor=BG,
        elevation=0,
        shadow_color="transparent",
    )

    # ── Scrollable body ───────────────────────────────────────────────────────
    body = ft.Column(
        controls=[
            # ── RENTAL DETAILS ──────────────────────────────────────────────
            section_header("RENTAL DETAILS"),
            ft.Container(height=12),
            field_label("Customer"),
            ft.Container(height=12),
            customer_dropdown,
            ft.Container(height=16),
            field_label("Equipment"),
            ft.Container(height=4),
            equipment_section,

            ft.Container(height=24),

            # ── DURATION ────────────────────────────────────────────────────
            section_header("DURATION"),
            ft.Container(height=8),
            ft.Row(
                controls=[
                    date_field("Start Date", "10/24/2023", start_date_ref, start_picker),
                    date_field("End Date",   "10/29/2023", end_date_ref, end_picker),
                ],
                spacing=12,
            ),

            ft.Container(height=24),

            # ── FINANCIALS ──────────────────────────────────────────────────
            section_header("FINANCIALS"),
            ft.Container(height=8),
            field_label("Security Deposit"),
            ft.Container(height=4),
            deposit_field,
            ft.Container(height=12),
            summary_card,

            ft.Container(height=24),
            confirm_btn,
            ft.Container(height=24),
        ],
        spacing=0,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # ── ft.View ───────────────────────────────────────────────────────────────
    return ft.View(
        route="/add_rental",
        bgcolor=BG,
        padding=ft.padding.symmetric(horizontal=16, vertical=8),
        appbar=app_bar,
        controls=[body],
    )