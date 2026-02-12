frappe.ui.form.on("Library Penalty", {

    validate(frm) {

        if (frm.doc.paid_amount > frm.doc.penalty_amount) {
            frappe.msgprint("Paid amount cannot exceed Penalty amount");
            frappe.validated = false;
        }

        if (frm.doc.status === "Paid" && !frm.doc.payment_date) {
            frappe.msgprint("Payment Date is required when status is Paid");
            frappe.validated = false;
        }
    }

});
