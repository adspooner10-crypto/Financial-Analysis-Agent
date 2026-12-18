
import json
import re
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from src.agents.tools import (
    get_financial_summary,
    get_category_breakdown,
    get_monthly_cash_flow,
    get_financial_forecast,
)
from src.agents.advanced_analysis import (
    calculate_combined_scenario,
    generate_comprehensive_report,
)

class FinancialAgentState(TypedDict):
    question: str
    profile_type: str
    tool_name: str
    tool_result: str
    response: str


def format_currency(amount: float):
    return f"${amount:,.2f}"


def is_scenario_question(question: str):
    question = question.lower()

    return any(word in question for word in [
        "what if",
        "reduce",
        "reduced",
        "cut",
        "lower",
        "decrease",
        "save",
        "saving",
    ]) and "%" in question
def is_advanced_scenario_question(question: str):
    question = question.lower()

    ranked_terms = [
        "largest expense",
        "second-largest",
        "second largest",
        "biggest expense",
        "top two",
        "top 2",
    ]

    percentage_count = len(
        re.findall(r"\d+(?:\.\d+)?\s*%", question)
    )

    return (
        percentage_count >= 2
        and any(term in question for term in ranked_terms)
    )


def get_requested_limit(question: str):
    question = question.lower()

    numbers = {
        "one": 1, "two": 2, "three": 3,
        "four": 4, "five": 5, "six": 6,
        "seven": 7, "eight": 8, "nine": 9,
        "ten": 10,
    }

    match = re.search(r"\btop\s+(\d+)\b", question)

    if match:
        return min(int(match.group(1)), 20)

    for word, number in numbers.items():
        if re.search(rf"\btop\s+{word}\b", question):
            return number

    return 3


def select_financial_tool(question: str):
    question = question.lower()

    if is_scenario_question(question):
        return get_category_breakdown

    if any(word in question for word in [
        "forecast", "predict", "projection", "future"
    ]):
        return get_financial_forecast

    if any(word in question for word in [
        "monthly", "cash flow", "cashflow"
    ]):
        return get_monthly_cash_flow

    if any(word in question for word in [
        "category", "categories", "breakdown",
        "spending", "expense", "expenses",
        "cost", "costs", "top", "largest",
        "highest"
    ]):
        return get_category_breakdown

    return get_financial_summary


def find_expense_category(question, expense_items):
    question = question.lower()

    aliases = {
        "groceries": ["grocery", "groceries"],
        "transportation": ["transportation", "transport"],
        "healthcare": ["healthcare", "health care", "medical"],
        "utilities": ["utilities", "utility"],
        "subscriptions": ["subscriptions", "subscription"],
        "marketing": ["marketing", "advertising"],
        "payroll": ["payroll", "staff costs", "employee costs"],
        "office": ["office", "office costs"],
        "rent": ["rent", "rental"],
        "dining": ["dining", "restaurants", "restaurant"],
        "insurance": ["insurance"],
    }

    for item in expense_items:
        category = item["category"].lower().replace("_", " ")
        terms = aliases.get(
            item["category"].lower(),
            [category]
        )

        if any(
            re.search(
                rf"\b{re.escape(term)}\b",
                question
            )
            for term in terms
        ):
            return item

    return None


def analyze_financial_scenario(
    question,
    profile,
    expense_items,
    summary,
):
    percentage_match = re.search(
        r"(\d+(?:\.\d+)?)\s*%",
        question
    )

    if not percentage_match:
        return (
            "Please specify a percentage reduction, "
            "such as 15%."
        )

    reduction_percentage = float(percentage_match.group(1))

    if not 0 < reduction_percentage <= 100:
        return "Please enter a reduction greater than 0% and no more than 100%."

    selected_expense = find_expense_category(
        question,
        expense_items
    )

    if not selected_expense:
        available = ", ".join(
            item["category"].replace("_", " ")
            for item in expense_items
        )

        return (
            "I couldn't identify the expense category. "
            f"Available expense categories: {available}. "
            "Please mention one of these categories."
        )

    current_expense = selected_expense["amount"]

    annual_savings = (
        current_expense * reduction_percentage / 100
    )

    monthly_savings = annual_savings / 12

    current_total_expenses = summary["total_expenses"]
    current_income = summary["total_income"]
    current_net_cash_flow = summary["net_cash_flow"]

    revised_expenses = (
        current_total_expenses - annual_savings
    )

    revised_net_cash_flow = (
        current_net_cash_flow + annual_savings
    )

    revised_margin = (
        revised_net_cash_flow / current_income * 100
        if current_income > 0
        else 0
    )

    category_name = selected_expense["category"].replace(
        "_", " "
    ).title()

    return "\n".join([
        "### What-If Financial Analysis",
        "",
        f"**Profile:** {profile.title()}",
        f"**Expense category:** {category_name}",
        f"**Proposed reduction:** {reduction_percentage:.2f}%",
        "",
        "#### Potential Savings",
        f"- Current annual category expense: {format_currency(current_expense)}",
        f"- Estimated monthly savings: **{format_currency(monthly_savings)}**",
        f"- Estimated annual savings: **{format_currency(annual_savings)}**",
        "",
        "#### Revised Financial Position",
        f"- Current annual expenses: {format_currency(current_total_expenses)}",
        f"- Revised annual expenses: **{format_currency(revised_expenses)}**",
        f"- Current net cash flow: {format_currency(current_net_cash_flow)}",
        f"- Revised net cash flow: **{format_currency(revised_net_cash_flow)}**",
        f"- Revised net cash flow margin: **{revised_margin:.2f}%**",
        "",
        "#### Interpretation",
        f"Reducing {category_name.lower()} spending by "
        f"{reduction_percentage:.2f}% would improve the "
        f"historical annual net cash flow by "
        f"**{format_currency(annual_savings)}**, assuming "
        "all other income and expenses remain unchanged.",
        "",
        "_Scenario estimate based on the historical transaction dataset. "
        "Monthly savings are calculated as one-twelfth of annual savings. "
        "This is a hypothetical analysis, not a guaranteed outcome._",
    ])


def format_expense_insights(
    expense_items,
    total_expenses,
    question,
):
    question = question.lower()

    expense_items = sorted(
        expense_items,
        key=lambda item: item["amount"],
        reverse=True,
    )

    is_ranked_request = any(word in question for word in [
        "top", "largest", "highest", "biggest"
    ])

    if is_ranked_request:
        selected_items = expense_items[:get_requested_limit(question)]
    else:
        selected_items = expense_items

    lines = [
        "### Expense Analysis",
        "",
        f"Total expenses: **{format_currency(total_expenses)}**",
        "",
    ]

    selected_total = 0

    for index, item in enumerate(selected_items, start=1):
        amount = item["amount"]

        percentage = (
            amount / total_expenses * 100
            if total_expenses > 0
            else 0
        )

        selected_total += amount

        lines.extend([
            f"**{index}. {item['category'].replace('_', ' ').title()}**",
            f"- Amount: {format_currency(amount)}",
            f"- Share of total expenses: **{percentage:.2f}%**",
            "",
        ])

    if is_ranked_request:
        selected_percentage = (
            selected_total / total_expenses * 100
            if total_expenses > 0
            else 0
        )

        lines.extend([
            "---",
            f"**Combined total:** {format_currency(selected_total)}",
            f"**Combined share:** {selected_percentage:.2f}%",
        ])

    return "\n".join(lines)


def format_summary(result):
    lines = [
        "### Financial Summary",
        "",
        f"**Total income:** {format_currency(result['total_income'])}",
        f"**Total expenses:** {format_currency(result['total_expenses'])}",
        f"**Net cash flow:** {format_currency(result['net_cash_flow'])}",
        "",
    ]

    if result.get("savings_rate") is not None:
        lines.append(
            f"**Savings rate:** {result['savings_rate']:.2f}%"
        )

    if result.get("operating_margin") is not None:
        lines.append(
            f"**Operating margin:** {result['operating_margin']:.2f}%"
        )

    return "\n".join(lines)


def financial_agent(state: FinancialAgentState):
    question = state["question"]
    profile = state["profile_type"]

    selected_tool = select_financial_tool(question)
    if (
        is_advanced_scenario_question(question)
        or "comprehensive analysis" in question.lower()
        or "overall financial performance" in question.lower()
        or "monthly cash flow trends" in question.lower()
    ):
        summary_result = json.loads(
            get_financial_summary.invoke({
                "profile_type": profile
            })
        )

        category_result = json.loads(
            get_category_breakdown.invoke({
                "profile_type": profile
            })
        )

        monthly_result = json.loads(
            get_monthly_cash_flow.invoke({
                "profile_type": profile
            })
        )

        forecast_result = json.loads(
            get_financial_forecast.invoke({
                "profile_type": profile
            })
        )

        expense_items = [
            item for item in category_result
            if item["direction"] == "expense"
        ]

        response = generate_comprehensive_report(
            question,
            expense_items,
            summary_result,
            monthly_result,
            forecast_result,
        )

        response = (
            f"**FinSight AI | {profile.title()} Financial Analysis**\n\n"
            f"{response}\n\n"
            "_Development Mode: Calculations generated using "
            "FinSight AI financial analytics tools._"
        )

        return {
            "tool_name": "comprehensive_financial_analysis",
            "tool_result": json.dumps({
                "summary": summary_result,
                "categories": category_result,
                "monthly_cash_flow": monthly_result,
                "forecast": forecast_result,
            }),
            "response": response,
        }
    result = selected_tool.invoke({
        "profile_type": profile
    })

    parsed_result = json.loads(result)

    if selected_tool.name == "get_category_breakdown":

        expense_items = [
            item for item in parsed_result
            if item["direction"] == "expense"
        ]

        summary_result = json.loads(
            get_financial_summary.invoke({
                "profile_type": profile
            })
        )

        if is_advanced_scenario_question(question):
            response = calculate_combined_scenario(
                question,
                expense_items,
                summary_result,
            )

        elif is_scenario_question(question):
            response = analyze_financial_scenario(
                question,
                profile,
                expense_items,
                summary_result,
            )
        else:
            response = format_expense_insights(
                expense_items,
                summary_result["total_expenses"],
                question,
            )

    elif selected_tool.name == "get_financial_summary":
        response = format_summary(parsed_result)

    elif selected_tool.name == "get_monthly_cash_flow":
        lines = ["### Monthly Cash Flow", ""]

        for item in parsed_result:
            lines.extend([
                f"**{item['month']}**",
                f"- Income: {format_currency(item['total_income'])}",
                f"- Expenses: {format_currency(item['total_expenses'])}",
                f"- Net cash flow: {format_currency(item['net_cash_flow'])}",
                "",
            ])
        
    
        response = "\n".join(lines)

    else:
        lines = [
            "### Financial Forecast",
            "",
            "These are projections based on historical data.",
            "",
        ]

        for item in parsed_result:
            lines.extend([
                f"**{item['forecast_month']}**",
                f"- Predicted income: {format_currency(item['predicted_income'])}",
                f"- Predicted expenses: {format_currency(item['predicted_expenses'])}",
                f"- Predicted net cash flow: {format_currency(item['predicted_net_cash_flow'])}",
                "",
            ])
        if parsed_result:
            freshness = parsed_result[0]

            lines.extend([
                "## Forecast Data Freshness",
                "",
                f"- Historical data through: **{freshness.get('historical_data_through', 'Unavailable')}**",
                f"- Forecast generated on: **{freshness.get('forecast_generated_on', 'Unavailable')}**",
                f"- Age of historical data: **{freshness.get('data_age_months', 'Unavailable')} months**",
                "",
            ])
        response = "\n".join(lines)

    response = (
        f"**FinSight AI | {profile.title()} Financial Analysis**\n\n"
        f"{response}\n\n"
        "_Development Mode: Calculations generated using "
        "FinSight AI financial analytics tools._"
    )

    return {
        "tool_name": selected_tool.name,
        "tool_result": result,
        "response": response,
    }


def build_graph():
    workflow = StateGraph(FinancialAgentState)

    workflow.add_node("financial_agent", financial_agent)

    workflow.add_edge(START, "financial_agent")
    workflow.add_edge("financial_agent", END)

    return workflow.compile()


def run_agent(question: str, profile_type: str = "personal"):
    profile_type = profile_type.lower().strip()

    if profile_type not in ["personal", "business"]:
        raise ValueError(
            "Profile must be personal or business."
        )

    graph = build_graph()

    result = graph.invoke({
        "question": question,
        "profile_type": profile_type,
        "tool_name": "",
        "tool_result": "",
        "response": "",
    })

    return result["response"]
