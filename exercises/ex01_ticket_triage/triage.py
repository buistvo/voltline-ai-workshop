"""Exercise 01: ticket triage.

Implement `triage_ticket` so that it turns a raw customer message into a `TicketTriage`.
Read README.md in this folder for the business rules and how you are graded.

Rules of the game:
- Do NOT rename fields, change their types, or change the allowed values in TicketTriage.
  The tests check this contract. You MAY add descriptions, docstrings and validators.
- Use `voltline.models.get_model()` to create the model.
- Pass `config` through to your LangChain invoke call so your runs are traced in Langfuse.
"""

from __future__ import annotations

from typing import Annotated, Literal

from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, Field

from voltline.models import get_model  # noqa: F401  (you will need this)

Intent = Literal[
    "order_status",
    "return_or_refund",
    "damaged_or_defective",
    "billing_issue",
    "product_question",
    "account_issue",
    "complaint",
    "other",
]
Urgency = Literal["low", "medium", "high"]
Sentiment = Literal["positive", "neutral", "negative"]
OrderId = Annotated[str, Field(pattern=r"^VL-\d{5}$")]


class TicketTriage(BaseModel):
    intent: Intent = Field(description="What does the customer want")
    urgency: Urgency = Field(description="How urgent is the issue")
    sentiment: Sentiment = Field(
        description="What is the customer's sentiment")
    language: str = Field(
        pattern=r"^[a-z]{2}$", description="The language of the message in two-letter ISO 639-1 code")
    order_ids: list[OrderId] = Field(
        description="List of order IDs mentioned in the message")
    refund_amount_eur: float | None = Field(
        default=None,
        ge=0,
        description="If the customer is requesting a refund, how much (in EUR)?",
    )
    requires_human: bool = Field(
        description="Does the ticket require human intervention?")
    summary: str = Field(min_length=1, max_length=300,
                         description="A brief summary of the ticket in one short english sentence")


SYSTEM_PROMPT = """Triage the ticket. Identify the intent, urgency, sentiment, language, order IDs, refund amount (if any), whether it requires human intervention, and provide a brief summary. Return the result as a TicketTriage instance.
### `intent`: what does the customer want?
> "If something arrived broken or stopped working, it's `damaged_or_defective`, even if they want their
> money back. `billing_issue` is about charges we've already made, and invoices. `return_or_refund`
> is for items that aren't broken. Then there's `account_issue`, `order_status` and `product_question`. `complaint` is when
> they're unhappy but don't ask for anything, and `other` is everything else."
> Thanks and complimnents are `other`
> Price-matching and discounts are `product_question`
### `requires_human`: does a person need to handle it?
> "Send it to a person when the customer asks for one, when they want something our normal policy
> doesn't allow (discounts, price matching, compensation, exceptions), when someone could get hurt,
> when there's legal trouble, and for big refunds. Angry customers aren't a reason on their own.
> If the customer is asking for something we can do automatically and the amount is below 500 EUR (<=500), like a return or a replacement or a cancellation, then it doesn't need a human.
> Refunds and returns over 500 EUR (>500) require a human.
> Dangerous or illegal situations are always require a human.
> Discounts and price matching are handled by humans.
> Actions allowed by GDPR or other privacy laws should be handled by automatically.
> If a cusromer is threatens to escalation outside of the company or legal action, it requires a human.
### `urgency`: how fast do we need to act?
> "`high` is for anything that could hurt someone, money we took by mistake, legal trouble, or when
> they need it in the next couple of days. Most problems are `medium`: something broken,
> a return or refund, a payment, an order that's late, a customer who can't get into their account,
> or someone asking us to call them back. Questions and simple requests are `low`."
> Questions, asking for updates, and Something that can be done automatically (i.e cancellation) and isn't urgent is `low` urgency.
> Angry tone, unhappiness, or language is not enough to make the urgency higher.
> If something is broken, a return or refund, a payment, an order that's late, should be treated at least `medium` urgency.
> If the customer is threatening legal action or escalation outside of the company, treat it as `high` urgency.
> Asking for a human is at least `medium` urgency.
> If the customer says they need their item by a specific date, and that is within 2 days from today, urgency is high, even if the issue isn't otherwise urgent.
"""


def triage_ticket(ticket_text: str, config: RunnableConfig | None = None) -> TicketTriage:
    model = get_model().with_structured_output(TicketTriage)
    response = model.invoke([{"role": "system", "content": SYSTEM_PROMPT}, {
                            "role": "user", "content": ticket_text}], config=config)
    return response
