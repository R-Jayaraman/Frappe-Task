import frappe
from frappe.model.document import Document
from frappe.utils import add_days, date_diff
from decimal import Decimal


class LibraryTransaction(Document):

    def before_submit(self):
        if self.type == "Issue":
            self.issue_article()
        elif self.type == "Return":
            self.return_article()


    def issue_article(self):

        if not self.issue_date:
            frappe.throw("Issue Date required")


        membership = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": 1,
                "from_date": ("<=", self.issue_date),
                "to_date": (">=", self.issue_date),
            },
        )

        if not membership:
            frappe.throw("No valid membership")

        # Unpaid penalty check

        unpaid = frappe.db.exists(
            "Library Penalty",
            {
                "library_member": self.library_member,
                "type": "Unpaid",
                "docstatus": ["!=", 2]
            },      
        )

        if unpaid:
            frappe.throw("Unpaid penalty exists")


        settings = frappe.get_single("Library Setting")

        max_limit = int(settings.maximum_number_of_issued_articles or 0)
        loan_period = int(settings.loan_period or 0)

        if max_limit < 0:
            max_limit = 0

        if loan_period < 0:
            loan_period = 0

        # Issue count check

        if max_limit > 0:
            issued_count = frappe.db.count(
                "Library Transaction",
                {
                    "library_member": self.library_member,
                    "type": "Issue",
                    "docstatus": 1,
                },
            ) or 0

            if issued_count >= max_limit:
                frappe.throw("Maximum issue limit reached")

        # Expected return date

        if loan_period > 0:
            self.expected_return_date = add_days(
                self.issue_date,
                loan_period
            )

        # Article quantity update

        article = frappe.get_doc("Article", self.article, for_update=True)

        issued_qty = int(article.issued_quantity or 0)
        total_qty = int(article.total_quantity or 0)
        available_qty = int(article.available_quantity )

        if available_qty <= 0:
            frappe.throw("No copies available")

        new_issued = issued_qty + 1

        if new_issued > total_qty:
            frappe.throw("Issue quantity exceeds total quantity")

        article.db_set("issued_quantity", new_issued)
        article.db_set("available_quantity", total_qty - new_issued)

    # return logic

    def return_article(self):

        if not self.actual_return_date:
            frappe.throw("Actual Return Date required")

        # Find last issue record

        issue = frappe.db.get_value(
            "Library Transaction",
            {
                "article": self.article,
                "library_member": self.library_member,
                "type": "Issue",
                "docstatus": 1,
            },
            ["issue_date", "expected_return_date"],
            order_by="creation desc",
            as_dict=True,
        )

        if not issue:
            frappe.throw("No Issue record found")

        self.issue_date = issue.issue_date
        self.expected_return_date = issue.expected_return_date

        # Delay calculation

        delay = 0

        if self.expected_return_date and self.actual_return_date:
            delay = int(
                date_diff(
                    self.actual_return_date,
                    self.expected_return_date
                ) or 0
            )

        # Penalty calculation

        settings = frappe.get_single("Library Setting")
        rate = float(settings.penalty_rate_per_day or 0)

        penalty_amount = Decimal("0.00")

        if delay > 0 and rate > 0:
            penalty_amount = (
                Decimal(str(delay)) *
                Decimal(str(rate))
            ).quantize(Decimal("0.01"))

            # Create penalty record
            penalty = frappe.new_doc("Library Penalty")
            penalty.library_member = self.library_member
            penalty.penalty_amount = float(penalty_amount)
            penalty.paid_amount = penalty_amount  
            penalty.type = "Unpaid"                      
            penalty.flags.ignore_permissions = True
            penalty.insert()


 
        self.penalty_amount = float(penalty_amount)

        # Article quantity update

        article = frappe.get_doc("Article", self.article, for_update=True)

        issued_qty = int(article.issued_quantity or 0)
        total_qty = int(article.total_quantity or 0)

        if issued_qty <= 0:
            frappe.throw("Nothing to return")

        new_issued = issued_qty - 1

        article.db_set("issued_quantity", new_issued)
        article.db_set("available_quantity", total_qty - new_issued)
