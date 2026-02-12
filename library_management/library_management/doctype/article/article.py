import frappe
from frappe.model.document import Document

class Article(Document):

    def validate(self):

        if not self.total_quantity:
            self.total_quantity = 0

        if not self.issued_quantity:
            self.issued_quantity = 0

        if self.issued_quantity > self.total_quantity:
            frappe.throw(
                "Issued Quantity cannot be greater than Total Quantity"
            )

        self.available_quantity = (
            self.total_quantity - self.issued_quantity
        )
