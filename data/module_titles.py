MODULE_TITLES = {
    1: "Economic Thought and Models",
    2: "Consumer Choice",
    3: "Supply & Demand",
    4: "Market Analysis: Elasticity & Surplus",
    5: "Factor Markets",
    6: "Growth, Inequality & the Global Economy",
    7: "Inequality",
    8: "Inequality Applications",
    9: "Cost of Production",
    10: "Profit Maximization and Efficiency",
    11: "Imperfect Competition and Game Theory",
    12: "Market Failures and Policy",
}

TITLE_SUFFIXES = {
    6: (" — ", "Bridge Lecture"),
    8: (" - ", "Extension"),
}


def module_title(number: int, *, italic_note: bool = False) -> str:
    title = MODULE_TITLES[number]
    if number in TITLE_SUFFIXES:
        separator, note = TITLE_SUFFIXES[number]
        title += separator + (f"*{note}*" if italic_note else note)
    return title


def module_heading(number: int, *, italic_note: bool = False) -> str:
    return f"Module {number}: {module_title(number, italic_note=italic_note)}"


MODULE_LABELS = {number: module_heading(number) for number in MODULE_TITLES}
