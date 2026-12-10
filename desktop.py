"""Multilingual fixture lookup and passport validity check."""
from app import find_rules, validate
from ui_kit import Window, action, field, launch, panel, text


def create():
    win = Window("GULF CORRIDOR", "Itinerary check", "English   /   മലയാളം   /   हिन्दी", "#006856", "#e6f4ee", "#133e37", "DejaVu Serif")
    win.body.setDirection(win.body.TopToBottom)
    from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout
    form = panel(win.body, "Traveller details")
    inputs = QHBoxLayout()
    form.addLayout(inputs)
    columns = [QVBoxLayout() for _ in range(3)]
    for column in columns:
        inputs.addLayout(column)
    query = field(columns[0], "Destination in any supported language", "ദുബായ്")
    months = field(columns[1], "Passport validity · months", "8")
    otb = field(columns[2], "Airline OK-to-Board confirmed", ["No", "Yes"])
    report = panel(win.body, "Fixture assessment", True)
    destination = text("", "metric")
    summary = text("")
    report.addWidget(destination)
    report.addWidget(summary)
    report.addStretch()
    report.addWidget(text("Illustrative rules • Verify actual travel requirements with the carrier and authorities.", "note"))

    def check():
        matches = find_rules(query.text())
        if len(matches) != 1:
            raise ValueError("Enter one supported destination")
        country = matches[0]["country"]
        result = validate(country, int(months.text()), "visit", "ECNR", otb=otb.currentText() == "Yes")
        destination.setText(country + "  /  Visit")
        summary.setText(result["status"].replace("_", " ").title() + "\n\n" + "\n".join(result["checks"]))
        win.feedback.setText("Matched fixture: " + result["rule_id"])

    action(form, "Check itinerary", lambda: win.attempt(check))
    check()
    return win


if __name__ == "__main__":
    launch(create)
