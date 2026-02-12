from frappe.model.document import Document

class LibraryMember(Document):

    def before_save(self):

        if self.last_name:
            self.full_name = self.first_name + " " + self.last_name
        else:
            self.full_name = self.first_name
