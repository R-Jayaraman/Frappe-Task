frappe.ui.form.on('Meta Learning', {

    // 1️⃣ Validate runs when user clicks SAVE
    validate: function(frm) {


        // Age validation
        if (frm.doc.age === undefined || frm.doc.age === null) {
            frappe.msgprint("Age is required");
            frappe.validated = false;
            return;
        }

        if (frm.doc.age <= 0) {
            frappe.msgprint("Age must be greater than 0");
            frappe.validated = false;
            return;
        }

        if (frm.doc.age > 120) {
            frappe.msgprint("Age must be less than or equal to 120");
            frappe.validated = false;
            return;
        }
    },

    // 2️⃣ Auto-calculate Is Adult (UI logic)
    age: function(frm) {
        if (frm.doc.age && frm.doc.age >= 18) {
            frm.set_value('is_adult', 1);
        } else {
            frm.set_value('is_adult', 0);
        }
    }

});
