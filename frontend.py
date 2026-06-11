from nicegui import ui
import requests

API_URL = "http://127.0.0.1:8000"

login_code = ""
transfer_code = ""

customer = {
    "status": "NO ACCOUNT",
    "balance": 0.00,
    "account_number": "-",
    "notifications": ["Welcome to MyBank."],
    "transactions": [],
}

current_page = {"name": "login"}


def mask_account(account: str) -> str:
    if account == "-":
        return "-"
    return account[:-3] + "XXX"


def money(amount: float) -> str:
    return f"RM {amount:,.2f}"


def go_to(page_name: str):
    current_page["name"] = page_name
    page.refresh()


@ui.refreshable
def page():
    if current_page["name"] == "login":
        show_login()
    else:
        show_app_layout()


def show_login():
    global login_code

    with ui.card().classes("absolute-center w-96 p-6"):
        ui.label("🏦 MyBank").classes("text-4xl font-bold")
        ui.label("Secure Online Banking")

        email = ui.input("Email").classes("w-full")
        password = ui.input("Password", password=True).classes("w-full")

        code = ui.input("Email Verification Code").classes("w-full")
        code.set_visibility(False)

        login_btn = ui.button("Login").classes("w-full")
        verify_btn = ui.button("Verify Code").classes("w-full")
        verify_btn.set_visibility(False)

        def request_code():
            global login_code

            if not email.value or not password.value:
                ui.notify("Please enter email and password", color="negative")
                return

            login_code = "123456"
            ui.notify("Verification code sent. Demo code: 123456", color="positive")
            code.set_visibility(True)
            verify_btn.set_visibility(True)
            login_btn.set_visibility(False)

        def verify():
            if code.value == login_code:
                ui.notify("Login successful", color="positive")
                go_to("dashboard")
            else:
                ui.notify("Invalid verification code", color="negative")

        login_btn.on_click(request_code)
        verify_btn.on_click(verify)

        ui.separator()
        ui.label("New customer?")

        def register_dialog():
            with ui.dialog() as dialog, ui.card().classes("w-96"):
                ui.label("New Customer Registration").classes("text-2xl font-bold")

                full_name = ui.input("Full Name").classes("w-full")
                email_reg = ui.input("Email Address").classes("w-full")
                phone = ui.input("Phone Number").classes("w-full")
                password_reg = ui.input("Password", password=True).classes("w-full")
                confirm = ui.input("Confirm Password", password=True).classes("w-full")

                def register():
                    if not all([
                        full_name.value,
                        email_reg.value,
                        phone.value,
                        password_reg.value,
                        confirm.value,
                    ]):
                        ui.notify("Please complete all fields", color="negative")
                        return

                    if password_reg.value != confirm.value:
                        ui.notify("Passwords do not match", color="negative")
                        return

                    customer["notifications"].append(
                        "Registration successful. Please login to continue."
                    )
                    ui.notify("Registration successful", color="positive")
                    dialog.close()

                ui.button("Register", on_click=register).classes("w-full")
                ui.button("Cancel", on_click=dialog.close).classes("w-full")

            dialog.open()

        ui.button("Register for New Customer", on_click=register_dialog).classes("w-full")


def show_app_layout():
    with ui.row().classes("w-full no-wrap"):
        with ui.column().classes("bg-blue-900 text-white p-4").style(
            "width:250px; min-height:100vh"
        ):
            ui.label("🏦 MyBank").classes("text-3xl font-bold")
            ui.button("Dashboard", on_click=lambda: go_to("dashboard")).classes("w-full")
            ui.button("Open Account", on_click=lambda: go_to("open_account")).classes("w-full")
            ui.button("Transfer Money", on_click=lambda: go_to("transfer")).classes("w-full")
            ui.button("Transactions", on_click=lambda: go_to("transactions")).classes("w-full")
            ui.button("Notifications", on_click=lambda: go_to("notifications")).classes("w-full")
            ui.button("Logout", on_click=lambda: go_to("login")).classes("w-full")

        with ui.column().classes("p-8 w-full"):
            if current_page["name"] == "dashboard":
                dashboard_content()
            elif current_page["name"] == "open_account":
                open_account_content()
            elif current_page["name"] == "transfer":
                transfer_content()
            elif current_page["name"] == "transactions":
                transactions_content()
            elif current_page["name"] == "notifications":
                notifications_content()


def dashboard_content():
    ui.label("Customer Dashboard").classes("text-3xl font-bold")

    with ui.row():
        with ui.card().classes("w-80 bg-blue-500 text-white p-4"):
            ui.label("Account Status")
            ui.label(customer["status"]).classes("text-2xl font-bold")

        with ui.card().classes("w-80 bg-green-500 text-white p-4"):
            ui.label("Available Balance")
            ui.label(money(customer["balance"])).classes("text-2xl font-bold")

        with ui.card().classes("w-80 bg-pink-500 text-white p-4"):
            ui.label("Account Number")
            ui.label(mask_account(customer["account_number"])).classes("text-2xl font-bold")

    ui.separator()

    if customer["status"] == "NO ACCOUNT":
        ui.label("You do not have a bank account yet.")
        ui.button("Open New Account", on_click=lambda: go_to("open_account"))

    elif customer["status"] == "APPLICATION PENDING":
        ui.label("Your application is pending bank staff review.")

    elif customer["status"] == "AWAITING INITIAL FUNDING":
        ui.label("Your account is approved. Please complete initial funding.")
        ui.button("View Funding Instruction", on_click=lambda: go_to("notifications"))

    elif customer["status"] == "ACTIVE":
        ui.label("Your account is active. You may now transfer money.")
        ui.button("Transfer Money", on_click=lambda: go_to("transfer"))


def open_account_content():
    ui.label("Account Opening Application").classes("text-3xl font-bold")

    ic = ui.input("IC Number").classes("w-full")
    identity = ui.input("Identity Card File Name").classes("w-full")
    selfie = ui.input("Selfie Verification File Name").classes("w-full")
    phone = ui.input("Phone Number").classes("w-full")
    address = ui.input("Residential Address").classes("w-full")
    occupation = ui.input("Occupation").classes("w-full")
    income = ui.input("Income Range").classes("w-full")

    terms = ui.checkbox("I confirm all information is true.")
    privacy = ui.checkbox("I consent to personal data processing.")
    funding = ui.checkbox("I agree to own-name funding only.")

    def submit():
        if not all([
            ic.value,
            identity.value,
            selfie.value,
            phone.value,
            address.value,
            occupation.value,
            income.value,
        ]):
            ui.notify("Please complete all fields", color="negative")
            return

        if not terms.value or not privacy.value or not funding.value:
            ui.notify("Please tick all declarations", color="negative")
            return

        payload = {
            "ic_number": ic.value,
            "phone_number": phone.value,
            "address": address.value,
            "occupation": occupation.value,
            "income_range": income.value,
            "identity_card_path": identity.value,
            "selfie_path": selfie.value,
            "terms_accepted": terms.value,
            "privacy_consent": privacy.value,
            "own_account_funding_acknowledged": funding.value,
        }

        try:
            response = requests.post(
                f"{API_URL}/customer/applications",
                params={"user_id": 1},
                json=payload,
                timeout=5,
            )

            if response.status_code == 200:
                customer["status"] = "APPLICATION PENDING"
                customer["notifications"].append(
                    "Your account opening application has been submitted and is pending review."
                )
                ui.notify("Application submitted successfully", color="positive")
                go_to("dashboard")
            else:
                ui.notify(f"Backend error: {response.text}", color="negative")

        except requests.exceptions.RequestException as error:
            ui.notify(f"Backend connection error: {error}", color="negative")

    ui.button("Submit Application", on_click=submit).classes("bg-blue-600 text-white")


def transfer_content():
    ui.label("Transfer Money").classes("text-3xl font-bold")

    if customer["status"] != "ACTIVE":
        ui.label("Transfer is only available after account activation.")
        return

    recipient = ui.input("Recipient Name").classes("w-full")
    account = ui.input("Recipient Account Number").classes("w-full")
    amount = ui.number("Amount", min=1).classes("w-full")
    reference = ui.input("Reference").classes("w-full")
    otp = ui.input("OTP").classes("w-full")

    def send_otp():
        global transfer_code

        if not all([recipient.value, account.value, amount.value, reference.value]):
            ui.notify("Please complete transfer details", color="negative")
            return

        if float(amount.value) > customer["balance"]:
            ui.notify("Insufficient balance", color="negative")
            return

        transfer_code = "654321"
        ui.notify("OTP sent. Demo OTP: 654321", color="positive")

    def confirm():
        if otp.value != transfer_code:
            ui.notify("Invalid OTP", color="negative")
            return

        customer["balance"] -= float(amount.value)
        customer["transactions"].append(
            f"Transfer RM {float(amount.value):,.2f} to "
            f"{recipient.value} ({mask_account(account.value)})"
        )
        customer["notifications"].append(
            f"Transfer to {recipient.value} successful."
        )
        ui.notify("Transfer successful", color="positive")
        go_to("dashboard")

    ui.button("Send OTP", on_click=send_otp)
    ui.button("Confirm Transfer", on_click=confirm)


def transactions_content():
    ui.label("Transaction History").classes("text-3xl font-bold")

    if not customer["transactions"]:
        ui.label("No transactions yet.")
        return

    for transaction in customer["transactions"]:
        with ui.card().classes("w-full"):
            ui.label(transaction)


def notifications_content():
    ui.label("Notifications").classes("text-3xl font-bold")

    for notification in customer["notifications"]:
        with ui.card().classes("w-full"):
            ui.label(notification)

    ui.separator()

    def check_account_status():
        try:
            response = requests.get(
                f"{API_URL}/customer/dashboard",
                params={"user_id": 1},
                timeout=5,
            )

            if response.status_code != 200:
                ui.notify(f"Backend error: {response.text}", color="negative")
                return

            data = response.json()
            accounts = data.get("accounts", [])

            if not accounts:
                ui.notify("No approved account found yet", color="warning")
                return

            account = accounts[0]

            customer["account_number"] = account["account_number"]
            customer["balance"] = account["balance"]
            backend_status = str(account["status"])

            if backend_status == "AWAITING_INITIAL_FUNDING":
                customer["status"] = "AWAITING INITIAL FUNDING"
                customer["notifications"].append(
                    "Your account opening application is approved. "
                    "Please deposit money via online transfer using your own name. "
                    "Third-party funding is not allowed."
                )
                ui.notify("Approval notification received", color="positive")
                go_to("notifications")

            elif backend_status == "ACTIVE":
                customer["status"] = "ACTIVE"
                customer["notifications"].append(
                    "Your account is active. You may now transfer money."
                )
                ui.notify("Account active", color="positive")
                go_to("dashboard")

            else:
                ui.notify(f"Current account status: {backend_status}", color="warning")

        except requests.exceptions.RequestException as error:
            ui.notify(f"Backend connection error: {error}", color="negative")

    ui.button(
        "Check Account Status",
        on_click=check_account_status,
    ).classes("bg-blue-600 text-white")

    if customer["status"] == "AWAITING INITIAL FUNDING":
        with ui.card().classes("w-full bg-yellow-100"):
            ui.label("Account Opening Successful").classes("text-xl font-bold")
            ui.label(
                "Please deposit money via online transfer using a bank account "
                "registered under your own name."
            )
            ui.label("Third-party funding is not allowed.")

        def fund_account():
            customer["status"] = "ACTIVE"
            customer["balance"] = 100.00
            customer["transactions"].append("+ RM 100.00 Initial Funding")
            customer["notifications"].append(
                "Your initial funding has been received. Your account is now active."
            )
            ui.notify("Initial funding successful. Account activated.", color="positive")
            go_to("dashboard")

        ui.button(
            "I Have Transferred Using My Own Account",
            on_click=fund_account,
        ).classes("bg-green-600 text-white")

    elif customer["status"] == "ACTIVE":
        with ui.card().classes("w-full bg-green-100"):
            ui.label("Your account is active.")
            ui.label("You may now transfer money using OTP verification.")


page()

ui.run(
    title="Online Banking System",
    port=8080,
    reload=False
)