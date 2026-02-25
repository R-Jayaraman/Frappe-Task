import frappe
from frappe.model.document import Document


class LibraryMember(Document):

    def before_save(self):
        if self.last_name:
            self.full_name = self.first_name + " " + self.last_name
        else:
            self.full_name = self.first_name

    def after_insert(self):

        frappe.enqueue(
            send_welcome_email_job,
            queue="default",
            member_email=self.email_address,
            member_name=self.full_name
        )

def send_welcome_email_job(member_email, member_name):

    frappe.sendmail(
        recipients=member_email,
        subject="Welcome to the Library",
        message=f"""Dear {member_name},

Welcome to the Library!
We are glad to have you as a member.

Best regards,
Library Team"""
    )