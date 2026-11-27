"""Idempotently seed the Azure DevOps QA Agent demo backlog.

Run only against the explicitly configured demo project.  It never prints secrets.
"""
from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.azure_devops.client import AzureDevOpsClient

PREFIX = "[QA Agent Demo]"
COMMON = "QA-Agent-Demo; Functional; Regression; E-Commerce"

STORIES = [
    ("User Registration", "Authentication", "As a new customer, I want to register with my name, email and password so that I can access the application.",
     ["First name, last name, email, password and confirmation are required; trim names.", "Email is valid and unique case-insensitively.", "Password is 8–64 characters with upper, lower, digit and special character; confirmation matches.", "Terms acceptance is required; success creates one account and shows confirmation.", "Invalid input has field-specific errors and creates no partial account."],
     "Valid: Ada/Lovelace/ada@example.test/ValidPass1!; duplicate: ADA@example.test; invalid email: ada@; empty fields; mismatch; passwords of 7, 8 and 65 characters."),
    ("User Login", "Authentication", "As a registered customer, I want to log in securely so that I can access my account.",
     ["Email and password are mandatory; email matching is case-insensitive and password matching is case-sensitive.", "Valid login reaches account dashboard and resets failed-attempt count.", "Invalid credentials show a generic error; password is masked.", "Five consecutive failures lock the account for 15 minutes.", "Protected pages reject unauthenticated users and logout invalidates the session."],
     "Valid/invalid/empty credentials; locked account; case variants; active and expired session."),
    ("Forgot Password and Password Reset", "Authentication", "As a registered customer, I want to reset my forgotten password so that I can regain access.",
     ["A valid email is required; registered and unregistered email receive the same generic confirmation.", "Reset links expire after 30 minutes and can be used once.", "New password follows the registration policy and confirmation must match.", "Invalid/expired tokens have an error; old password and active sessions are invalidated after reset.", "New password allows a successful login."],
     "Registered/unregistered email; valid, expired and reused tokens; valid and invalid replacement passwords."),
    ("Product Search", "Catalog", "As a customer, I want to search by keyword so that I can find relevant products quickly.",
     ["Complete/partial product names and SKU are supported case-insensitively; whitespace is ignored.", "Input length is 2–100 characters.", "Matches display name, price and availability and contain no unrelated products.", "No match has a meaningful empty state; special/invalid input is handled safely.", "Clearing search restores the default listing."],
     "Product names, partial names, SKUs, case variants, whitespace, special characters, empty, 1/2/100/101-character terms."),
    ("Product Filtering and Sorting", "Catalog", "As a customer, I want to filter and sort products so that I can find products matching my preferences.",
     ["Filter category, inclusive minimum/maximum price and availability, including combinations.", "Minimum cannot exceed maximum and negative prices are invalid.", "Sort price ascending/descending or alphabetically while preserving filters.", "Clearing filters restores original listing; no matches show a meaningful message."],
     "Multiple categories, prices at inclusive boundaries, in/out-of-stock products, negative and reversed ranges."),
    ("Shopping Cart Management", "Cart", "As a customer, I want to manage products in my cart so that I can review purchases before checkout.",
     ["Available products can be added; repeated add increments quantity.", "Quantity is 1–10 and cannot exceed stock; zero, negative and non-numeric values are invalid.", "Remove items and recalculate line totals and subtotal immediately.", "Out-of-stock products cannot be added; empty cart has a message; cart persists for active session."],
     "Products with different prices/stock; quantities 0,1,10,11; non-numeric; empty cart and refresh."),
    ("Checkout and Order Placement", "Checkout", "As a customer, I want to complete checkout so that I can place an order successfully.",
     ["A non-empty authenticated cart is required.", "Name, address, city, state, Indian six-digit postal code and ten-digit phone are mandatory.", "Summary shows items, quantities, subtotal, shipping, discount and final total; stock is revalidated.", "Simulated payment/COD success creates a unique order, reduces inventory and then clears cart.", "Repeat/failed submissions neither duplicate orders nor reduce stock/clear cart."],
     "Authenticated/anonymous user; valid/invalid postal and phone; empty cart; stock change; repeat submit; COD only."),
    ("Discount Coupon Application", "Checkout", "As a customer, I want to apply discount coupons so that I can receive eligible discounts.",
     ["SAVE10 gives 10% at subtotal >= INR 1,000, capped at INR 500.", "INR 1,000 qualifies and INR 999 does not; invalid/expired coupons show errors.", "Only one coupon is active; duplicate apply never multiplies discount.", "Removing coupon restores total; cart changes recalculate eligibility; total never becomes negative."],
     "SAVE10 and invalid/expired codes; subtotals INR 999, 1000, 1001, 4999, 5000 and 5001."),
    ("Order History and Order Details", "Orders", "As a registered customer, I want to view previous orders so that I can track purchases.",
     ["Only authenticated owners view their history, newest first.", "Each order shows ID, date, total and status; details show items, quantities, prices and shipping.", "Status/date filtering works; no orders has an empty state.", "Changing an ID/URL cannot expose another customer order; invalid IDs error; totals equal placed order."],
     "Multiple users, statuses, date ranges, no-order user, valid/invalid/cross-user order IDs."),
    ("Order Cancellation", "Orders", "As a customer, I want to cancel an eligible order so that I can stop an unwanted purchase.",
     ["Only owner may cancel Pending or Confirmed orders after confirmation and mandatory reason.", "Shipped, Delivered and Cancelled orders cannot be cancelled.", "Success changes status to Cancelled and restores stock exactly once.", "Repeated requests do not restore stock twice; cancelled orders remain visible and unrelated orders are unchanged."],
     "Orders for each status, owners/non-owners, empty reason, confirm/cancel choice and repeated cancellation."),
]

def html_description(title, domain_tag, persona, rules, data):
    rules_html = "".join(f"<li>{escape(rule)}</li>" for rule in rules)
    gwt = "".join(f"<li><b>Given</b> the required preconditions, <b>when</b> {escape(rule.lower())}, <b>then</b> the stated business rule is enforced.</li>" for rule in rules)
    return f"""<h2>Business objective</h2><p>{escape(persona)}</p>
<h2>Preconditions</h2><ul><li>Approved non-production QA Agent demo environment and deterministic seeded data are available.</li><li>Test credentials and fixtures are isolated from production.</li></ul>
<h2>Functional requirements and business rules</h2><ul>{rules_html}</ul>
<h2>Acceptance criteria (Given / When / Then)</h2><ul>{gwt}</ul>
<h2>Test data examples</h2><p>{escape(data)}</p>
<h2>Expected business outcome</h2><p>The {escape(title.lower())} capability is reliable, secure and traceable through generated test cases and approved automation.</p>"""

def existing_id(client, title):
    query = {"query": f"SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Title] = '{title.replace(chr(39), chr(39)*2)}'"}
    result = client.request("POST", "wit/wiql?api-version=7.1", json_data=query).json()
    rows = result.get("workItems", [])
    return rows[0]["id"] if rows else None

def main():
    client = AzureDevOpsClient()
    created = []
    for title, domain_tag, persona, rules, data in STORIES:
        full_title = f"{PREFIX} {title}"
        work_item_id = existing_id(client, full_title)
        if not work_item_id:
            patch = [
                {"op":"add", "path":"/fields/System.Title", "value":full_title},
                {"op":"add", "path":"/fields/System.Description", "value":html_description(title, domain_tag, persona, rules, data)},
                {"op":"add", "path":"/fields/Microsoft.VSTS.Common.AcceptanceCriteria", "value":"<ul>" + "".join(f"<li>{escape(rule)}</li>" for rule in rules) + "</ul>"},
                {"op":"add", "path":"/fields/System.Tags", "value":f"{COMMON}; {domain_tag}"},
                {"op":"add", "path":"/fields/Microsoft.VSTS.Common.Priority", "value":2},
            ]
            response = client.request("POST", "wit/workitems/$User%20Story?api-version=7.1", json_data=patch, content_type="application/json-patch+json").json()
            work_item_id = response["id"]
            state = "CREATED"
        else:
            state = "EXISTING"
        print(f"{state}|{work_item_id}|{full_title}")
        created.append(work_item_id)
    print("TOTAL=" + str(len(created)))

if __name__ == "__main__":
    main()
