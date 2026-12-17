
import re


def rank_expense_categories(expense_items):
    """Return expense categories ranked from highest to lowest."""

    expenses = [
        {
            "category": item["category"],
            "amount": float(item["amount"]),
        }
        for item in expense_items
        if float(item["amount"]) > 0
    ]

    return sorted(
        expenses,
        key=lambda item: item["amount"],
        reverse=True,
    )


def identify_scenario_reductions(question, expense_items):
    """
    Identify percentage reductions for ranked categories.

    Example:
    Reduce my largest expense by 15%
    and my second-largest expense by 10%.
    """

    ranked = rank_expense_categories(expense_items)
    question = question.lower()

    patterns = [
        (
            "second",
            r"\b(?:second|2nd)[\s-]+(?:largest|biggest|highest)\b"
            r".{0,70}?\bby\s+(\d+(?:\.\d+)?)\s*%",
        ),
        (
            "first",
            r"\b(?:largest|biggest|highest|first)\b"
            r".{0,70}?\bby\s+(\d+(?:\.\d+)?)\s*%",
        ),
        (
            "third",
            r"\b(?:third|3rd)[\s-]+(?:largest|biggest|highest)\b"
            r".{0,70}?\bby\s+(\d+(?:\.\d+)?)\s*%",
        ),
    ]

    reductions = []

    for rank_name, pattern in patterns:
        match = re.search(pattern, question)

        if not match:
            continue

        percentage = float(match.group(1))

        if not 0 < percentage <= 100:
            raise ValueError(
                "Reduction percentages must be greater than 0 "
                "and no more than 100."
            )

        rank_index = {
            "first": 0,
            "second": 1,
            "third": 2,
        }[rank_name]

        if rank_index >= len(ranked):
            raise ValueError(
                f"Not enough expense categories to identify "
                f"the {rank_name}-largest category."
            )

        selected = ranked[rank_index]

        reductions.append({
            "category": selected["category"],
            "current_amount": selected["amount"],
            "percentage": percentage,
            "annual_savings": (
                selected["amount"] * percentage / 100
            ),
        })

    if not reductions:
        raise ValueError(
            "I couldn't identify a ranked expense reduction. "
            "Try specifying the largest or second-largest "
            "expense category and its reduction percentage."
        )

    categories = [
        item["category"].lower()
        for item in reductions
    ]


    if len(categories) != len(set(categories)):
        raise ValueError(
            "The same expense category was selected more than once."
        )

    # Keep results in largest-to-smallest ranking order.
    ranked_positions = {
        item["category"]: index
        for index, item in enumerate(ranked)
    }

    reductions.sort(
        key=lambda item: ranked_positions[item["category"]]
    )

    return reductions



def calculate_combined_scenario(
    question,
    expense_items,
    summary,
):
    """Calculate combined savings across multiple categories."""

    reductions = identify_scenario_reductions(
        question,
        expense_items,
    )

    total_savings = sum(
        item["annual_savings"]
        for item in reductions
    )

    monthly_savings = total_savings / 12

    current_expenses = float(summary["total_expenses"])
    current_income = float(summary["total_income"])
    current_cash_flow = float(summary["net_cash_flow"])

    revised_expenses = current_expenses - total_savings
    revised_cash_flow = current_cash_flow + total_savings

    revised_margin = (
        revised_cash_flow / current_income * 100
        if current_income > 0
        else 0
    )

    lines = [
        "### Advanced Multi-Category Scenario Analysis",
        "",
        "#### Selected Expense Reductions",
        "",
    ]

    for item in reductions:
        lines.extend([
            f"**{item['category'].replace('_', ' ').title()}**",
            f"- Current expense: ${item['current_amount']:,.2f}",
            f"- Proposed reduction: {item['percentage']:.2f}%",
            f"- Estimated annual savings: "
            f"${item['annual_savings']:,.2f}",
            "",
        ])

    lines.extend([
        "---",
        "#### Combined Financial Impact",
        "",
        f"- Total annual savings: **${total_savings:,.2f}**",
        f"- Average monthly savings: **${monthly_savings:,.2f}**",
        f"- Current annual expenses: ${current_expenses:,.2f}",
        f"- Revised annual expenses: **${revised_expenses:,.2f}**",
        f"- Current net cash flow: ${current_cash_flow:,.2f}",
        f"- Revised net cash flow: **${revised_cash_flow:,.2f}**",
        f"- Revised cash flow margin: **{revised_margin:.2f}%**",
        "",
        "#### Interpretation",
        (
            f"These changes would improve historical annual "
            f"net cash flow by ${total_savings:,.2f}, assuming "
            "income and all other expenses remain unchanged."
        ),
        "",
        "_Illustrative scenario based on historical transaction "
        "data. These are estimates, not guaranteed savings._",
    ])

    return "\n".join(lines)


def generate_comprehensive_report(
    question,
    expense_items,
    summary,
    monthly_items,
    forecast_items,
):
    """Combine financial analytics into one comprehensive report."""

    ranked = rank_expense_categories(expense_items)

    total_expenses = float(summary["total_expenses"])
    total_income = float(summary["total_income"])
    net_cash_flow = float(summary["net_cash_flow"])

    lines = [
        "# FinSight AI | Comprehensive Financial Analysis",
        "",
        "## 1. Overall Financial Performance",
        "",
        f"- Total income: **${total_income:,.2f}**",
        f"- Total expenses: **${total_expenses:,.2f}**",
        f"- Net cash flow: **${net_cash_flow:,.2f}**",
    ]

    savings_rate = (
        net_cash_flow / total_income * 100
        if total_income > 0 else 0
    )

    lines.extend([
        "## 7. Forecast Data Freshness",
        "",
    ])

    if forecast_items:
        freshness = forecast_items[0]

        historical_date = freshness.get(
            "historical_data_through",
            "Unavailable"
        )

        generated_date = freshness.get(
            "forecast_generated_on",
            "Unavailable"
        )

        data_age = freshness.get(
            "data_age_months",
            "Unavailable"
        )

        lines.extend([
            f"- Historical data through: **{historical_date}**",
            f"- Forecast generated on: **{generated_date}**",
            f"- Age of historical data: **{data_age} months**",
            "",
        ])
    else:
        lines.extend([
            "Forecast freshness information is unavailable.",
            "",
        ])

    lines.extend([
        "---",
        "_Analysis based on historical transaction data and "
        "illustrative projections. Forecasts and potential savings "
        "are estimates, not guarantees._",
    ])

    for index, item in enumerate(ranked[:3], start=1):
        percentage = (
            item["amount"] / total_expenses * 100
            if total_expenses > 0 else 0
        )

        lines.extend([
            f"**{index}. {item['category'].replace('_', ' ').title()}**",
            f"- Annual expense: ${item['amount']:,.2f}",
            f"- Share of total expenses: {percentage:.2f}%",
            "",
        ])

    top_three_total = sum(
        item["amount"] for item in ranked[:3]
    )

    top_three_percentage = (
        top_three_total / total_expenses * 100
        if total_expenses > 0 else 0
    )

    lines.extend([
        f"Combined top-three expenses: **${top_three_total:,.2f}**",
        f"Combined share of expenses: **{top_three_percentage:.2f}%**",
        "",
        "## 3. Monthly Cash Flow Trends",
        "",
    ])

    if monthly_items:
        cash_flows = [
            float(item["net_cash_flow"])
            for item in monthly_items
        ]

        for item in monthly_items:
            lines.extend([
                f"**{item['month']}**",
                f"- Income: ${float(item['total_income']):,.2f}",
                f"- Expenses: ${float(item['total_expenses']):,.2f}",
                f"- Net cash flow: ${float(item['net_cash_flow']):,.2f}",
                "",
            ])

        if len(cash_flows) >= 2:
            change = cash_flows[-1] - cash_flows[0]

            trend = (
                "improved" if change > 0
                else "declined" if change < 0
                else "remained unchanged"
            )

            lines.append(
                f"Cash flow {trend} by ${abs(change):,.2f} "
                "between the first and last reported months."
            )
            lines.append("")
    else:
        lines.extend([
            "Monthly cash-flow data is unavailable.",
            "",
        ])

    lines.extend([
        "## 4. Three-Month Financial Forecast",
        "",
    ])

    if forecast_items:
        for item in forecast_items:
            lines.extend([
                f"**{item['forecast_month']}**",
                f"- Predicted income: ${float(item['predicted_income']):,.2f}",
                f"- Predicted expenses: ${float(item['predicted_expenses']):,.2f}",
                f"- Predicted net cash flow: ${float(item['predicted_net_cash_flow']):,.2f}",
                "",
            ])
    else:
        lines.extend([
            "Forecast data is unavailable.",
            "",
        ])

    lines.extend([
        "## 5. Expense Reduction Scenario",
        "",
    ])

    try:
        reductions = identify_scenario_reductions(
            question,
            expense_items,
        )

        total_savings = sum(
            item["annual_savings"] for item in reductions
        )

        revised_expenses = total_expenses - total_savings
        revised_cash_flow = net_cash_flow + total_savings

        for item in reductions:
            lines.extend([
                f"**{item['category'].replace('_', ' ').title()}**",
                f"- Reduction: {item['percentage']:.2f}%",
                f"- Estimated annual savings: ${item['annual_savings']:,.2f}",
                "",
            ])

        lines.extend([
            f"- Combined annual savings: **${total_savings:,.2f}**",
            f"- Average monthly savings: **${total_savings / 12:,.2f}**",
            f"- Revised annual expenses: **${revised_expenses:,.2f}**",
            f"- Revised net cash flow: **${revised_cash_flow:,.2f}**",
            "",
        ])

    except ValueError:
        lines.extend([
            "No ranked expense-reduction scenario was specified.",
            "",
        ])

    lines.extend([
        "## 6. Financial Opportunity",
        "",
    ])

    if ranked:
        largest = ranked[0]
        largest_percentage = (
            largest["amount"] / total_expenses * 100
            if total_expenses > 0 else 0
        )

        lines.extend([
            f"**{largest['category'].replace('_', ' ').title()}** "
            "is the largest expense category.",
            f"It represents {largest_percentage:.2f}% of total expenses.",
            "Reviewing this category offers the largest potential "
            "savings opportunity based on its current spending level.",
            "",
        ])
    else:
        lines.extend([
            "Insufficient expense data to identify an opportunity.",
            "",
        ])

    lines.extend([
        "---",
        "_Analysis based on historical transaction data and "
        "illustrative projections. Forecasts and potential savings "
        "are estimates, not guarantees._",
    ])

    return "\n".join(lines)

