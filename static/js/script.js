// Auto-close flash messages
document.addEventListener('DOMContentLoaded', () => {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(a => {
        setTimeout(() => {
            a.style.opacity = '0';
            a.style.transform = 'translateY(-8px)';
            a.style.transition = 'all 0.4s ease';
            setTimeout(() => a.remove(), 400);
        }, 4000);
    });

    // Password toggle
    const toggleBtns = document.querySelectorAll('.toggle-pw');
    toggleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const input = btn.previousElementSibling;
            if (input.type === 'password') {
                input.type = 'text';
                btn.textContent = '🙈';
            } else {
                input.type = 'password';
                btn.textContent = '👁️';
            }
        });
    });

    // Select-all checkbox for classes
    const selectAll = document.getElementById('selectAll');
    if (selectAll) {
        selectAll.addEventListener('change', () => {
            document.querySelectorAll('.class-checkbox').forEach(cb => {
                cb.checked = selectAll.checked;
            });
        });
    }

    // Active nav link
    const navLinks = document.querySelectorAll('.nav-link');
    const path = window.location.pathname;
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href && path.startsWith(href) && href !== '/') {
            link.classList.add('active');
        }
    });
});

// Confirm delete
function confirmDelete(form, msg) {
    if (confirm(msg || 'Are you sure you want to delete this timetable?')) {
        form.submit();
    }
}
