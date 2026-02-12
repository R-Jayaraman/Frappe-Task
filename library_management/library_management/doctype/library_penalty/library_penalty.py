import frappe
from frappe.model.document import Document


class LibraryPenalty(Document):

    def validate(self):
        if self.paid_amount == self.penalty_amount and self.penalty_amount:
            self.status = "Paid"
        else:
            self.status = "Unpaid"
    