import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus
from frappe.utils import date_diff, add_days


class LibraryTransaction(Document):

    def before_submit(self):
        # Handle the logic before submitting a transaction
        if self.type == "Issue":
            self._validate_membership()
            self._check_pending_penalty()
            self._check_maximum_limit()
            self._set_expected_return_date()
            self._issue_article()

        elif self.type == "Return":
            self._validate_return()
            self._calculate_penalty()
            self._return_article()

    # ISSUE LOGIC

    def _issue_article(self):
        # Issue an article to the member
        article = frappe.get_doc("Article", self.article)

        if article.quantity <= 0:
            frappe.throw("No copies available for this article")

        article.quantity -= 1
        article.save()

    def _set_expected_return_date(self):
        # Set the expected return date based on the loan period
        if not self.issue_date:
            return

        loan_period = frappe.db.get_single_value("Library Setting", "loan_period")

        if loan_period:
            self.expected_return_date = add_days(self.issue_date, int(loan_period))

    def _check_maximum_limit(self):
        # Check if the member has reached the maximum limit of issued articles
        max_articles = frappe.db.get_single_value("Library Setting", "maximum_number_of_issued_articles")

        if not max_articles:
            return

        count = frappe.db.count(
            "Library Transaction",
            {
                "library_member": self.library_member,
                "type": "Issue",
                "docstatus": DocStatus.submitted(),
            },
        )

        if count >= max_articles:
            frappe.throw("Maximum limit reached for issuing articles")

    def _validate_membership(self):
        # Validate if the member has an active membership
        valid_membership = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                "from_date": ("<=", self.issue_date),
                "to_date": (">=", self.issue_date),
            },
        )

        if not valid_membership:
            frappe.throw("The member does not have a valid membership")

    def _check_pending_penalty(self):
        # Check if the member has any unpaid penalties
        pending_penalty = frappe.db.exists(
            "Library Transaction",
            {
                "library_member": self.library_member,
                "type": "Return",
                "penalty_amount": (">", 0),
                "penalty_paid": 0,
                "docstatus": DocStatus.submitted(),
            },
        )

        if pending_penalty:
            frappe.throw("You have unpaid penalty. Please clear it before issuing a new article.")

    #RETURN LOGIC

    def _validate_return(self):
        # Validate if the article was issued to the member
        issued = frappe.db.exists(
            "Library Transaction",
            {
                "article": self.article,
                "library_member": self.library_member,
                "type": "Issue",
                "docstatus": DocStatus.submitted(),
            },
        )

        if not issued:
            frappe.throw("This article was not issued to this member")

    def _return_article(self):
        # Return the article and update its quantity
        article = frappe.get_doc("Article", self.article)
        article.quantity += 1
        article.save()

    def _calculate_penalty(self):
        # Calculate any penalty for late returns
        if not self.actual_return_date or not self.expected_return_date:
            self.penalty_amount = 0
            return

        delay_days = date_diff(self.actual_return_date, self.expected_return_date)

        if delay_days > 0:
            settings = frappe.get_single("Library Setting")
            self.penalty_amount = delay_days * settings.penalty_rate_per_day
        else:
            self.penalty_amount = 0