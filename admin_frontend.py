from nicegui import ui
import requests

API_URL = "http://127.0.0.1:8000"
admin_user_id = {"value": 2}

current_page = {"name": "login"}


def go_to(page_name: str):
    current_page["name"] = page_name
    page.refresh()


@ui.refreshable
def page():
    if current_page["name"] == "login":
        show_login()
    elif current_page["name"] == "dashboard":
        show_dashboard()
    elif current_page["name"] == "applications":
        show_applications()


def show_login():
    with ui.card().classes("absolute-center w-96 p-6"):
        ui.label("🏦 MyBank Admin").classes("text-4xl font-bold")
        ui.label("Bank Staff Portal")

        username = ui.input("Admin Email").classes("w-full")
        password = ui.input("Password", password=True).classes("w-full")

        def login():
            if not username.value or not password.value:
                ui.notify("Please enter admin email and password", color="negative")
                return

            ui.notify("Admin login successful", color="positive")
            go_to("dashboard")

        ui.button("Login", on_click=login).classes("w-full")


def admin_sidebar():
    with ui.column().classes("bg-gray-900 text-white p-4").style(
        "width:250px; min-height:100vh"
    ):
        ui.label("🏦 Admin").classes("text-3xl font-bold")

        ui.button("Dashboard", on_click=lambda: go_to("dashboard")).classes("w-full")
        ui.button("Applications", on_click=lambda: go_to("applications")).classes("w-full")
        ui.button("Logout", on_click=lambda: go_to("login")).classes("w-full")


def show_layout(content_function):
    with ui.row().classes("w-full no-wrap"):
        admin_sidebar()

        with ui.column().classes("p-8 w-full"):
            content_function()


def show_dashboard():
    show_layout(admin_dashboard_content)


def admin_dashboard_content():
    ui.label("Admin Dashboard").classes("text-3xl font-bold")

    with ui.row():
        with ui.card().classes("w-80 bg-blue-500 text-white p-4"):
            ui.label("Pending Applications").classes("text-xl font-bold")
            ui.label("Review and approve customer applications.")

        with ui.card().classes("w-80 bg-green-500 text-white p-4"):
            ui.label("Account Controls").classes("text-xl font-bold")
            ui.label("Activate, freeze, and unfreeze accounts.")

    ui.button(
        "View Customer Applications",
        on_click=lambda: go_to("applications"),
    ).classes("mt-4")


def show_applications():
    show_layout(applications_content)


def applications_content():
    ui.label("Customer Applications").classes("text-3xl font-bold")
    ui.label("Applications submitted by customers will appear below.")

    try:
        response = requests.get(
            f"{API_URL}/admin/applications",
            params={"user_id": admin_user_id["value"]},
            timeout=5,
        )

        if response.status_code != 200:
            ui.notify(
                f"Error loading applications: {response.text}",
                color="negative",
            )
            return

        applications = response.json()

    except requests.exceptions.RequestException as error:
        ui.notify(f"Backend connection error: {error}", color="negative")
        return

    if not applications:
        ui.label("No applications found.")
        return

    for application in applications:
        with ui.card().classes("w-full"):
            ui.label(
                f"Application ID: {application['id']}"
            ).classes("text-xl font-bold")

            ui.label(f"Customer ID: {application['customer_id']}")
            ui.label(f"IC Number: {application['ic_number']}")
            ui.label(f"Phone Number: {application['phone_number']}")
            ui.label(f"Status: {application['status']}")

            def approve(app_id=application["id"]):
                try:
                    approve_response = requests.post(
                        f"{API_URL}/admin/applications/{app_id}/approve",
                        params={"user_id": admin_user_id["value"]},
                        timeout=5,
                    )

                    if approve_response.status_code == 200:
                        ui.notify(
                            "Application approved successfully",
                            color="positive",
                        )
                        page.refresh()
                    else:
                        ui.notify(
                            f"Error: {approve_response.text}",
                            color="negative",
                        )

                except requests.exceptions.RequestException as error:
                    ui.notify(
                        f"Backend connection error: {error}",
                        color="negative",
                    )

            ui.button(
                "Approve Application",
                on_click=approve,
            ).classes("bg-green-600 text-white")


page()

ui.run(
    title="Admin Banking Portal",
    port=8081,
    reload=False,
)