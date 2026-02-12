import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus
from frappe.utils import today

class LibraryMembership(Document):

    def before_submit(self):
        exists = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                "to_date": (">", self.from_date),
            },
        )

        if exists:
            frappe.throw("There is already an active membership for this member")

    def before_save(self):
        today_date = today()
        
        if self.from_date and self.to_date:
            if self.from_date <= today_date <= self.to_date:
                self.membership_status = "Active"
            elif today_date > self.to_date:
                self.membership_status = "Expired"
            else:
                self.membership_status = "Non Active"
        else:
            self.membership_status = "Non Active"