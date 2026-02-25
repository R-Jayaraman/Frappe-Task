frappe.ui.form.on("Library Member",{
    refresh : function(frm) {
        frm.add_custom_button("New Membership", function() {
            frappe.set_route("List", "Library Membership");
        });
    }
})