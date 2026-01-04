document.addEventListener('DOMContentLoaded', function () {

    function recalcTotal() {
        let total = 0;

        // ===== Работы =====
        document.querySelectorAll(
            'tr.form-row.inline-related input[name^="orderwork_set"][name$="-price"]'
        ).forEach(input => {
            total += parseFloat(input.value) || 0;
        });

        // ===== Запчасти =====
        document.querySelectorAll(
            'tr.form-row.inline-related input[name^="orderpart_set"][name$="-quantity"]'
        ).forEach(qtyInput => {
            const row = qtyInput.closest('tr');
            const priceInput = row.querySelector(
                'input[name^="orderpart_set"][name$="-price"]'
            );

            const qty = parseFloat(qtyInput.value) || 0;
            const price = parseFloat(priceInput?.value) || 0;

            total += qty * price;
        });

        const totalField = document.getElementById('total_sum_display');
        if (totalField) {
            totalField.textContent = total.toFixed(2);
        }
    }

    function updateWorkFields(selectElem) {
        const workId = selectElem.value;
        if (!workId) return;

        const row = selectElem.closest('tr');

        fetch(`/admin/orders/work/json/${workId}/`)
            .then(res => res.json())
            .then(data => {
                row.querySelector('input[name$="-price"]').value = data.price.toFixed(2);
                row.querySelector('input[name$="-master_percent"]').value = data.master_percent.toFixed(2);
                recalcTotal();
            });
    }

    function attachListeners() {
        document.querySelectorAll(
            'select[id^="id_orderwork_set-"][id$="-work"]'
        ).forEach(select => {
            django.jQuery(select).on('select2:select', function () {
                updateWorkFields(this);
            });
        });

        document.querySelectorAll(
            'input[name$="-price"], input[name$="-quantity"]'
        ).forEach(input => {
            input.addEventListener('input', recalcTotal);
        });
    }

    attachListeners();

    document.body.addEventListener('DOMNodeInserted', function (e) {
        if (e.target.matches('tr.form-row')) {
            attachListeners();
        }
    });

});
